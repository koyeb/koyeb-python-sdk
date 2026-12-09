"""Tests that DeclarativeSnapshot applies workdir to files, copy, and commands."""

import os
import tempfile
import types
import unittest
from unittest.mock import patch

from koyeb.sandbox import Sandbox
from koyeb.sandbox.filesystem import SandboxFileExistsError
from koyeb.sandbox.snapshot import DeclarativeSnapshot


class _FakeFS:
    def __init__(self, *, mkdir_exists: bool = False):
        self.mkdir_exists = mkdir_exists
        self.calls = []

    def _get_client(self):
        return self

    def has_files_routes(self):
        return True

    def mkdir(self, path):
        self.calls.append(("mkdir", path))
        if self.mkdir_exists:
            raise SandboxFileExistsError(f"Directory already exists: {path}")

    def write_file(self, path, content, encoding="utf-8"):
        self.calls.append(("write_file", path, content))

    def upload_file(self, local, remote, **kwargs):
        self.calls.append(("upload_file", local, remote))

    def sync(self, local, remote, **kwargs):
        self.calls.append(("sync", local, remote))
        return {"uploaded": 0, "deleted": 0, "skipped": 0, "bytes": 0}


def _make_builder_stub(fs: _FakeFS):
    stub = types.SimpleNamespace(filesystem=fs, exec_calls=[])

    def _exec(command, cwd=None, timeout=None):
        stub.exec_calls.append((command, cwd, timeout))
        return types.SimpleNamespace(success=True, stdout="", stderr="")

    stub.exec = _exec
    stub.snapshot = lambda **kw: types.SimpleNamespace(operations=None)
    stub.delete = lambda: None
    return stub


class DeclarativeSnapshotWorkdirTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = self._tmp.name
        self.addCleanup(self._tmp.cleanup)

    def test_file_relative_and_absolute_paths_with_workdir(self):
        fs = _FakeFS()
        stub = _make_builder_stub(fs)
        snap = (
            DeclarativeSnapshot(
                name="t", image="img", workdir="/workspace", api_token="token"
            )
            .file("requirements.txt", "requests\n")
            .file("config/app.yml", "debug: true\n")
            .file("/etc/app.conf", "k=v\n")
        )

        with patch.object(Sandbox, "create", return_value=stub):
            snap.build("snap")

        self.assertEqual(
            fs.calls,
            [
                ("mkdir", "/workspace"),
                ("write_file", "/workspace/requirements.txt", "requests\n"),
                ("write_file", "/workspace/config/app.yml", "debug: true\n"),
                ("write_file", "/etc/app.conf", "k=v\n"),
            ],
        )

    def test_copy_relative_and_absolute_dst_with_workdir(self):
        src_file = os.path.join(self.base, "app.py")
        with open(src_file, "w") as f:
            f.write("print('ok')\n")
        src_dir = os.path.join(self.base, "pkg")
        os.makedirs(src_dir)

        fs = _FakeFS()
        stub = _make_builder_stub(fs)
        snap = (
            DeclarativeSnapshot(
                name="t", image="img", workdir="/workspace", api_token="token"
            )
            .copy(src_file, "app.py")
            .copy(src_dir, "pkg")
            .copy(src_file, "/opt/app.py")
        )

        with patch.object(Sandbox, "create", return_value=stub):
            snap.build("snap")

        self.assertEqual(
            fs.calls,
            [
                ("mkdir", "/workspace"),
                ("upload_file", src_file, "/workspace/app.py"),
                ("sync", src_dir, "/workspace/pkg"),
                ("upload_file", src_file, "/opt/app.py"),
            ],
        )

    def test_run_passes_workdir_as_cwd(self):
        fs = _FakeFS()
        stub = _make_builder_stub(fs)
        snap = (
            DeclarativeSnapshot(
                name="t", image="img", workdir="/workspace", api_token="token"
            )
            .run("pip install -r requirements.txt")
            .run("pytest", cwd="tests")
        )

        with patch.object(Sandbox, "create", return_value=stub):
            snap.build("snap")

        self.assertEqual(
            stub.exec_calls,
            [
                ("pip install -r requirements.txt", "/workspace", 300),
                ("cd tests && pytest", "/workspace", 300),
            ],
        )

    def test_existing_workdir_ignores_file_exists_error(self):
        fs = _FakeFS(mkdir_exists=True)
        stub = _make_builder_stub(fs)
        snap = (
            DeclarativeSnapshot(
                name="t", image="img", workdir="/tmp", api_token="token"
            )
            .file("req.txt", "pytest\n")
            .run("pip install -r req.txt")
        )

        with patch.object(Sandbox, "create", return_value=stub):
            snap.build("snap")

        self.assertEqual(
            fs.calls,
            [
                ("mkdir", "/tmp"),
                ("write_file", "/tmp/req.txt", "pytest\n"),
            ],
        )
        self.assertEqual(
            stub.exec_calls,
            [("pip install -r req.txt", "/tmp", 300)],
        )

    def test_without_workdir_preserves_paths_and_cwd_none(self):
        fs = _FakeFS()
        stub = _make_builder_stub(fs)
        snap = (
            DeclarativeSnapshot(name="t", image="img", api_token="token")
            .file("rel.txt", "hello")
            .run("echo hi")
        )

        with patch.object(Sandbox, "create", return_value=stub):
            snap.build("snap")

        self.assertEqual(fs.calls, [("write_file", "rel.txt", "hello")])
        self.assertEqual(stub.exec_calls, [("echo hi", None, 300)])


if __name__ == "__main__":
    unittest.main()
