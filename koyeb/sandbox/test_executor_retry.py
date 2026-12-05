import asyncio
import unittest
from unittest.mock import patch

import httpx

from koyeb.sandbox.executor_client import (
    AsyncSandboxClient,
    ConnectionInfo,
    SandboxClient,
)
from koyeb.sandbox.errors import (
    SandboxError,
    SandboxRequestError,
    SandboxServiceError,
    SandboxTimeoutError,
)


class _ScriptedHandler:
    """MockTransport handler playing a scripted sequence of responses/errors."""

    def __init__(self, steps):
        self.steps = list(steps)
        self.calls = 0

    def __call__(self, request):
        self.calls += 1
        step = self.steps.pop(0)
        if isinstance(step, Exception):
            raise step
        return step(request)

    @staticmethod
    def response(status_code, **kwargs):
        return lambda request: httpx.Response(status_code, request=request, **kwargs)


_CONN = ConnectionInfo(public_url="https://sb.example", routing_key=None, secret="s")


def _make_sync_client(handler):
    client = SandboxClient(_CONN)
    client._client = httpx.Client(transport=httpx.MockTransport(handler))
    return client, handler


def _make_async_client(handler):
    client = AsyncSandboxClient(_CONN)
    client._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return client, handler


class TestErrorHierarchy(unittest.TestCase):
    def test_service_error_is_request_error(self):
        self.assertTrue(issubclass(SandboxServiceError, SandboxRequestError))
        self.assertTrue(issubclass(SandboxRequestError, SandboxError))

    def test_service_error_message_unchanged(self):
        err = SandboxServiceError(status_code=503, message="boom")
        self.assertEqual(str(err), "Sandbox service error (503): boom")
        self.assertEqual(err.status_code, 503)


class TestSyncRetryScope(unittest.TestCase):
    """Executor requests retry all 5xx (not just 503) and network errors,
    with exponential backoff; 4xx wrap as SandboxRequestError."""

    def test_503_then_200(self):
        handler = _ScriptedHandler(
            [_ScriptedHandler.response(503), _ScriptedHandler.response(200)]
        )
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            response = client._request_with_retry("GET", "https://sb.example/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(handler.calls, 2)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0])

    def test_all_5xx_retried(self):
        handler = _ScriptedHandler(
            [
                _ScriptedHandler.response(500),
                _ScriptedHandler.response(502),
                _ScriptedHandler.response(504),
                _ScriptedHandler.response(200),
            ]
        )
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            response = client._request_with_retry("GET", "https://sb.example/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(handler.calls, 4)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0, 2.0, 4.0])

    def test_5xx_exhausted_raises_service_error(self):
        handler = _ScriptedHandler([_ScriptedHandler.response(500)] * 4)
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            with self.assertRaises(SandboxServiceError) as cm:
                client._request_with_retry("GET", "https://sb.example/health")
        self.assertEqual(cm.exception.status_code, 500)
        self.assertIsInstance(cm.exception, SandboxRequestError)
        self.assertEqual(handler.calls, 4)

    def test_4xx_wrapped_as_request_error(self):
        handler = _ScriptedHandler(
            [_ScriptedHandler.response(404, json={"error": "nope"})]
        )
        client, _ = _make_sync_client(handler)
        with self.assertRaises(SandboxRequestError) as cm:
            client._request_with_retry("GET", "https://sb.example/health")
        self.assertEqual(cm.exception.status_code, 404)
        self.assertIn("nope", str(cm.exception))
        self.assertNotIsInstance(cm.exception, httpx.HTTPStatusError)
        self.assertIsInstance(cm.exception, SandboxError)

    def test_network_error_retried_then_wrapped(self):
        handler = _ScriptedHandler(
            [
                lambda request: (_ for _ in ()).throw(
                    httpx.ConnectError("refused", request=request)
                )
            ]
            * 4
        )
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            with self.assertRaises(SandboxError) as cm:
                client._request_with_retry("GET", "https://sb.example/health")
        self.assertNotIsInstance(cm.exception, SandboxRequestError)
        self.assertEqual(handler.calls, 4)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0, 2.0, 4.0])

    def test_network_error_recovers(self):
        def connect_error(request):
            raise httpx.ConnectError("refused", request=request)

        handler = _ScriptedHandler([connect_error, _ScriptedHandler.response(200)])
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            response = client._request_with_retry("GET", "https://sb.example/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(handler.calls, 2)

    def test_timeout_still_sandbox_timeout(self):
        def read_timeout(request):
            raise httpx.ReadTimeout("too slow", request=request)

        handler = _ScriptedHandler([read_timeout])
        client, _ = _make_sync_client(handler)
        with self.assertRaises(SandboxTimeoutError):
            client._request_with_retry("GET", "https://sb.example/health")


class TestAsyncRetryScope(unittest.TestCase):
    def test_all_5xx_retried(self):
        handler = _ScriptedHandler(
            [
                _ScriptedHandler.response(500),
                _ScriptedHandler.response(503),
                _ScriptedHandler.response(200),
            ]
        )
        client, handler = _make_async_client(handler)

        async def run():
            with patch("koyeb.sandbox.executor_client.asyncio.sleep") as sleep:
                response = await client._request_with_retry(
                    "GET", "https://sb.example/health"
                )
                return response, sleep

        response, sleep = asyncio.run(run())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(handler.calls, 3)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0, 2.0])

    def test_4xx_wrapped_as_request_error(self):
        handler = _ScriptedHandler(
            [_ScriptedHandler.response(401, json={"error": "bad token"})]
        )
        client, _ = _make_async_client(handler)

        async def run():
            return await client._request_with_retry("GET", "https://sb.example/health")

        with self.assertRaises(SandboxRequestError) as cm:
            asyncio.run(run())
        self.assertEqual(cm.exception.status_code, 401)

    def test_network_error_retried_then_wrapped(self):
        def connect_error(request):
            raise httpx.ConnectError("refused", request=request)

        handler = _ScriptedHandler([connect_error] * 4)
        client, handler = _make_async_client(handler)

        async def run():
            with patch("koyeb.sandbox.executor_client.asyncio.sleep"):
                return await client._request_with_retry(
                    "GET", "https://sb.example/health"
                )

        with self.assertRaises(SandboxError) as cm:
            asyncio.run(run())
        self.assertNotIsInstance(cm.exception, SandboxRequestError)
        self.assertEqual(handler.calls, 4)


class TestRunNotRetried(unittest.TestCase):
    """/run and /start_process start a command: a 5xx or a dropped connection
    may come after it ran (the gateway's 504 on a /run over 5 min), so only a
    failed connect is retried."""

    def test_504_on_run_sent_once(self):
        handler = _ScriptedHandler(
            [_ScriptedHandler.response(504, text="stream timeout")]
            + [_ScriptedHandler.response(200, json={"code": 0})] * 3
        )
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            with self.assertRaises(SandboxServiceError) as cm:
                client.run("sleep 330")
        self.assertEqual(cm.exception.status_code, 504)
        self.assertEqual(handler.calls, 1)
        sleep.assert_not_called()

    def test_5xx_on_start_process_sent_once(self):
        handler = _ScriptedHandler([_ScriptedHandler.response(502)] * 4)
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            with self.assertRaises(SandboxServiceError):
                client.start_process("python -u server.py")
        self.assertEqual(handler.calls, 1)

    def test_dropped_connection_on_run_sent_once(self):
        def read_error(request):
            raise httpx.ReadError("connection reset", request=request)

        handler = _ScriptedHandler([read_error] * 4)
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            with self.assertRaises(SandboxError):
                client.run("echo hi")
        self.assertEqual(handler.calls, 1)

    def test_connect_error_on_run_retried(self):
        def connect_error(request):
            raise httpx.ConnectError("refused", request=request)

        handler = _ScriptedHandler(
            [connect_error, _ScriptedHandler.response(200, json={"code": 0})]
        )
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            self.assertEqual(client.run("echo hi"), {"code": 0})
        self.assertEqual(handler.calls, 2)

    def test_async_504_on_run_sent_once(self):
        handler = _ScriptedHandler([_ScriptedHandler.response(504)] * 4)
        client, handler = _make_async_client(handler)

        async def run():
            with patch("koyeb.sandbox.executor_client.asyncio.sleep"):
                return await client.run("sleep 330")

        with self.assertRaises(SandboxServiceError):
            asyncio.run(run())
        self.assertEqual(handler.calls, 1)

    def test_async_connect_error_on_run_retried(self):
        def connect_error(request):
            raise httpx.ConnectError("refused", request=request)

        handler = _ScriptedHandler(
            [connect_error, _ScriptedHandler.response(200, json={"code": 0})]
        )
        client, handler = _make_async_client(handler)

        async def run():
            with patch("koyeb.sandbox.executor_client.asyncio.sleep"):
                return await client.run("echo hi")

        self.assertEqual(asyncio.run(run()), {"code": 0})
        self.assertEqual(handler.calls, 2)


_SSE_DONE = (
    b'data: {"stream": "stdout", "data": "hi"}\n\ndata: {"code": 0, "error": false}\n\n'
)
_EVENTS = [{"stream": "stdout", "data": "hi"}, {"code": 0, "error": False}]


def _connect_error(request):
    raise httpx.ConnectError("refused", request=request)


class _CutSyncStream(httpx.SyncByteStream):
    """Sends one output line, then the connection drops."""

    def __iter__(self):
        yield b'data: {"stream": "stdout", "data": "hi"}\n\n'
        raise httpx.ReadError("connection reset")


class _CutAsyncStream(httpx.AsyncByteStream):
    async def __aiter__(self):
        yield b'data: {"stream": "stdout", "data": "hi"}\n\n'
        raise httpx.ReadError("connection reset")


async def _collect(agen):
    return [event async for event in agen]


class TestRunStreamingConnectRetry(unittest.TestCase):
    """/run_streaming starts a command too: like /run, only a failed connect
    (the request never left the client) is sent again, never once a response
    has started."""

    def test_connect_error_retried(self):
        handler = _ScriptedHandler(
            [_connect_error, _ScriptedHandler.response(200, content=_SSE_DONE)]
        )
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            events = list(client.run_streaming("echo hi"))
        self.assertEqual(events, _EVENTS)
        self.assertEqual(handler.calls, 2)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0])

    def test_connect_error_exhausted(self):
        handler = _ScriptedHandler([_connect_error] * 4)
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            with self.assertRaises(SandboxError):
                list(client.run_streaming("echo hi"))
        self.assertEqual(handler.calls, 4)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0, 2.0, 4.0])

    def test_connect_retry_stays_within_timeout(self):
        handler = _ScriptedHandler([_connect_error] * 4)
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep") as sleep:
            with self.assertRaises(SandboxError):
                list(client.run_streaming("echo hi", timeout=0.5))
        self.assertEqual(handler.calls, 1)
        sleep.assert_not_called()

    def test_dropped_stream_sent_once(self):
        handler = _ScriptedHandler(
            [lambda request: httpx.Response(200, stream=_CutSyncStream())] * 4
        )
        client, handler = _make_sync_client(handler)
        events = []
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            with self.assertRaises(SandboxError):
                for event in client.run_streaming("echo hi"):
                    events.append(event)
        self.assertEqual(events, _EVENTS[:1])
        self.assertEqual(handler.calls, 1)

    def test_5xx_sent_once(self):
        handler = _ScriptedHandler([_ScriptedHandler.response(502)] * 4)
        client, handler = _make_sync_client(handler)
        with patch("koyeb.sandbox.executor_client.time.sleep"):
            with self.assertRaises(SandboxServiceError):
                list(client.run_streaming("echo hi"))
        self.assertEqual(handler.calls, 1)

    def test_4xx_wrapped_with_body(self):
        handler = _ScriptedHandler(
            [_ScriptedHandler.response(400, json={"error": "invalid cwd"})]
        )
        client, handler = _make_sync_client(handler)
        with self.assertRaises(SandboxRequestError) as cm:
            list(client.run_streaming("echo hi"))
        self.assertNotIsInstance(cm.exception, SandboxServiceError)
        self.assertEqual(cm.exception.status_code, 400)
        self.assertIn("invalid cwd", cm.exception.body)
        self.assertEqual(handler.calls, 1)

    def test_async_4xx_wrapped_with_body(self):
        handler = _ScriptedHandler(
            [_ScriptedHandler.response(400, json={"error": "invalid cwd"})]
        )
        client, handler = _make_async_client(handler)

        async def run():
            return await _collect(client.run_streaming("echo hi"))

        with self.assertRaises(SandboxRequestError) as cm:
            asyncio.run(run())
        self.assertNotIsInstance(cm.exception, SandboxServiceError)
        self.assertEqual(cm.exception.status_code, 400)
        self.assertIn("invalid cwd", cm.exception.body)
        self.assertEqual(handler.calls, 1)

    def test_async_connect_error_retried(self):
        handler = _ScriptedHandler(
            [_connect_error, _ScriptedHandler.response(200, content=_SSE_DONE)]
        )
        client, handler = _make_async_client(handler)

        async def run():
            with patch("koyeb.sandbox.executor_client.asyncio.sleep") as sleep:
                return await _collect(client.run_streaming("echo hi")), sleep

        events, sleep = asyncio.run(run())
        self.assertEqual(events, _EVENTS)
        self.assertEqual(handler.calls, 2)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1.0])

    def test_async_dropped_stream_sent_once(self):
        handler = _ScriptedHandler(
            [lambda request: httpx.Response(200, stream=_CutAsyncStream())] * 4
        )
        client, handler = _make_async_client(handler)

        async def run():
            with patch("koyeb.sandbox.executor_client.asyncio.sleep"):
                return await _collect(client.run_streaming("echo hi"))

        with self.assertRaises(SandboxError):
            asyncio.run(run())
        self.assertEqual(handler.calls, 1)


if __name__ == "__main__":
    unittest.main()
