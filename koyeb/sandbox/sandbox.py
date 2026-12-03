# coding: utf-8

"""
Koyeb Sandbox - Python SDK for creating and managing Koyeb sandboxes
"""

from __future__ import annotations

import asyncio
import logging
import os
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union

from koyeb.api.api.deployments_api import DeploymentsApi
from koyeb.api.exceptions import ApiException
from koyeb.api.models.create_service import ServiceLifeCycle
from koyeb.api.models.egress_policy import EgressPolicy
from koyeb.api.models.egress_policy_mode import EgressPolicyMode
from koyeb.api.models.mesh_scope import MeshScope
from koyeb.api.models.network_policy import NetworkPolicy
from koyeb.api.models.update_service import UpdateService

from .executor_client import ConnectionInfo
from .control_plane import (
    AsyncControlPlane,
    DeploymentInfo,
    ServiceInfo,
    SyncControlPlane,
)
from .spec import SandboxSpec
from .clients import (
    create_sandbox_client,
    get_api_clients,
    get_async_api_clients,
)
from .egress import build_network_policy
from .errors import (
    MAX_PORT,
    MIN_PORT,
    InvalidPortError,
    MissingApiTokenError,
    NoSandboxSecretError,
    SandboxDeploymentError,
    SandboxError,
    SandboxTimeoutError,
    SidecarError,
)
from .sidecar import (
    EGRESS_WITH_SIDECARS,
    INACTIVITY_WITH_SIDECARS,
    SIDECARS_ENV,
    Sidecar,
    SidecarInfo,
    SidecarTimeoutError,
    check_sidecar_deployment,
    aligned_delete_after,
    match_sidecars,
    parse_sidecars_env,
    prepare_sidecars,
    sidecar_service_payloads,
    sidecars_env_value,
)
from .status import classify_deployment_status

logger = logging.getLogger(__name__)

DEFAULT_INSTANCE_WAIT_TIMEOUT = 60  # seconds
DEFAULT_POLL_INTERVAL = 0.5  # seconds
# Most sandboxes turn HEALTHY within seconds: wait_ready() polls fast for that
# long so it sees HEALTHY ~0.1s after it happens, not up to poll_interval later.
FAST_POLL_INTERVAL = 0.1  # seconds
FAST_POLL_WINDOW = 10.0  # seconds after wait_ready() starts


def _next_poll_interval(elapsed: float, current: float, poll_interval: float) -> float:
    """Interval before wait_ready()'s next check: FAST_POLL_INTERVAL during
    the first FAST_POLL_WINDOW seconds, then doubling up to poll_interval."""
    if elapsed < FAST_POLL_WINDOW:
        return min(FAST_POLL_INTERVAL, poll_interval)
    return min(current * 2, poll_interval)


if TYPE_CHECKING:
    from .exec import AsyncSandboxExecutor, SandboxExecutor
    from .executor_client import AsyncSandboxClient, SandboxClient
    from .filesystem import AsyncSandboxFilesystem, SandboxFilesystem
    from .snapshot import SnapshotType


@dataclass
class ProcessInfo:
    """Type definition for process information returned by list_processes."""

    id: str  # Process ID (UUID string)
    command: str  # The command that was executed
    status: str  # Process status (e.g., "running", "completed")
    pid: Optional[int] = None  # OS process ID (if running)
    exit_code: Optional[int] = None  # Exit code (if completed)
    started_at: Optional[str] = None  # ISO 8601 timestamp when process started
    completed_at: Optional[
        str
    ] = None  # ISO 8601 timestamp when process completed (if applicable)


@dataclass
class ExposedPort:
    """Result of exposing a port via TCP proxy."""

    port: int
    exposed_at: str

    def __str__(self) -> str:
        return f"ExposedPort(port={self.port}, exposed_at='{self.exposed_at}')"


def _cleanup_after_failure(sandbox: "Sandbox") -> bool:
    """Best-effort sandbox deletion after a failed create.

    Never raises: the original failure must be preserved and re-raised.
    Returns whether the deletion actually happened.
    """
    try:
        sandbox.delete()
        return True
    except Exception as e:
        logger.warning(f"Cleanup failed, sandbox '{sandbox.name}' may still exist: {e}")
        return False


async def _cleanup_after_failure_async(sandbox: "Sandbox") -> bool:
    """Async twin of _cleanup_after_failure for AsyncSandbox.delete."""
    try:
        await sandbox.delete()
        return True
    except Exception as e:
        logger.warning(f"Cleanup failed, sandbox '{sandbox.name}' may still exist: {e}")
        return False


def _keep_mesh(
    new_policy: Dict[str, Any], current_policy: Optional[Dict[str, Any]]
) -> Dict[str, Any]:
    """Carry the current mesh scope into a new network policy.

    update_network_policy only changes egress; replacing the whole
    network_policy would silently move the sandbox to another mesh."""
    mesh = (current_policy or {}).get("mesh")
    if mesh:
        new_policy = dict(new_policy)
        new_policy["mesh"] = mesh
    return new_policy


def _sidecar_ready(cp: SyncControlPlane, info: SidecarInfo) -> bool:
    """True when healthy, False while starting or on a transient API error
    (retried until the deadline); SidecarError on a terminal state."""
    try:
        deployment_id = cp.get_service(info.service_id).latest_deployment_id
        if not deployment_id:
            return False
        status = cp.get_deployment(deployment_id).status
    except Exception as e:
        logger.debug(f"Could not poll sidecar '{info.name}': {e}")
        return False
    return check_sidecar_deployment(info, status)


async def _sidecar_ready_async(cp: AsyncControlPlane, info: SidecarInfo) -> bool:
    """Async twin of _sidecar_ready."""
    try:
        deployment_id = (await cp.get_service(info.service_id)).latest_deployment_id
        if not deployment_id:
            return False
        status = (await cp.get_deployment(deployment_id)).status
    except Exception as e:
        logger.debug(f"Could not poll sidecar '{info.name}': {e}")
        return False
    return check_sidecar_deployment(info, status)


def _list_app_services(cp: SyncControlPlane, app_id: str) -> List["ServiceInfo"]:
    """Every WEB service of an app (paginated). Names are matched exactly by
    the caller: the API's name filter is a substring match."""
    services: List["ServiceInfo"] = []
    offset = 0
    while True:
        page, count = cp.list_services(
            offset=offset, limit=100, app_id=app_id, types=["WEB"]
        )
        services.extend(page)
        offset += 100
        if offset >= count or not page:
            return services


async def _list_app_services_async(
    cp: AsyncControlPlane, app_id: str
) -> List["ServiceInfo"]:
    """Async twin of _list_app_services."""
    services: List["ServiceInfo"] = []
    offset = 0
    while True:
        page, count = await cp.list_services(
            offset=offset, limit=100, app_id=app_id, types=["WEB"]
        )
        services.extend(page)
        offset += 100
        if offset >= count or not page:
            return services


def _find_sidecars(
    cp: SyncControlPlane, service: "ServiceInfo", env: Dict[str, Optional[str]]
) -> List[SidecarInfo]:
    """The sidecars listed in a sandbox's KOYEB_SIDECARS env, matched by
    exact name to the services of the sandbox's app.

    Raises SidecarError when the env is damaged, the lookup fails, or a
    listed sidecar is missing: a partial list would make update_lifecycle
    skip sidecars silently.
    """
    entries = parse_sidecars_env(env.get(SIDECARS_ENV))
    if not entries:
        return []
    try:
        services = _list_app_services(cp, service.app_id)
    except Exception as e:
        raise SidecarError(
            f"Could not look up the sidecars of sandbox '{service.name}': {e}"
        ) from e
    infos, missing = match_sidecars(entries, services)
    if missing:
        raise SidecarError(_missing_sidecars(service, missing))
    return infos


async def _find_sidecars_async(
    cp: AsyncControlPlane, service: "ServiceInfo", env: Dict[str, Optional[str]]
) -> List[SidecarInfo]:
    """Async twin of _find_sidecars."""
    entries = parse_sidecars_env(env.get(SIDECARS_ENV))
    if not entries:
        return []
    try:
        services = await _list_app_services_async(cp, service.app_id)
    except Exception as e:
        raise SidecarError(
            f"Could not look up the sidecars of sandbox '{service.name}': {e}"
        ) from e
    infos, missing = match_sidecars(entries, services)
    if missing:
        raise SidecarError(_missing_sidecars(service, missing))
    return infos


def _missing_sidecars(service: "ServiceInfo", missing: List[str]) -> str:
    names = ", ".join(f"'{n}'" for n in missing)
    return (
        f"Sandbox '{service.name}' lists sidecar {names} but its app has no "
        "such service (deleted?)"
    )


def _lists_sidecars(definition: Dict[str, Any]) -> bool:
    """True when a deployment definition (dict) carries KOYEB_SIDECARS."""
    return any(
        e.get("key") == SIDECARS_ENV and e.get("value")
        for e in definition.get("env") or []
    )


def _remaining(deadline: float) -> float:
    """Seconds left before ``deadline`` (time.monotonic), at least 1 so the
    final readiness check still runs."""
    return max(1.0, deadline - time.monotonic())


def _app_outcome(deleted: Optional[bool], app_id: str) -> str:
    """What happened to the app after a failed create with sidecars.
    ``deleted`` is None when it was kept on purpose."""
    if deleted is None:
        return (
            f"The sandbox was not created; app {app_id} was kept for inspection. "
            "Delete it when done."
        )
    if deleted:
        return "The sandbox was not created and its app was deleted."
    return (
        f"The sandbox was not created and app {app_id} could not be deleted: "
        "delete it, its sidecars keep running until then."
    )


def _with_outcome(error: BaseException, outcome: str) -> None:
    error.args = (f"{error.args[0] if error.args else error} {outcome}",) + tuple(
        error.args[1:]
    )


def _sidecar_timeout_error(
    pending: List[SidecarInfo], timeout: float
) -> SidecarTimeoutError:
    names = ", ".join(f"'{i.name}'" for i in pending)
    return SidecarTimeoutError(
        f"Sidecar {names} did not become healthy within {timeout:.0f} seconds "
        "(its first port must accept TCP connections; raise timeout or the "
        "sidecar's startup_grace_period for slow images)"
    )


def _create_sidecars(
    cp: SyncControlPlane, sidecars: List[Sidecar], app_id: str, spec: SandboxSpec
) -> List[SidecarInfo]:
    """Create the sidecar services in the sandbox's app."""
    infos = []
    for sidecar, payload in zip(
        sidecars, sidecar_service_payloads(sidecars, app_id, spec)
    ):
        try:
            service_id = cp.create_service(payload)
        except ApiException as e:
            raise SidecarError(f"Failed to create sidecar '{sidecar.name}': {e}") from e
        infos.append(SidecarInfo(sidecar.name, service_id, list(sidecar.ports)))
    return infos


def _wait_sidecars(
    cp: SyncControlPlane, infos: List[SidecarInfo], timeout: float, poll_interval: float
) -> None:
    """Wait until every sidecar is healthy; SidecarError on failure or timeout."""
    start = time.time()
    interval = min(FAST_POLL_INTERVAL, poll_interval)
    pending = list(infos)
    while True:
        pending = [i for i in pending if not _sidecar_ready(cp, i)]
        if not pending:
            return
        if time.time() - start >= timeout:
            raise _sidecar_timeout_error(pending, timeout)
        time.sleep(interval)
        interval = _next_poll_interval(time.time() - start, interval, poll_interval)


async def _create_sidecars_async(
    cp: AsyncControlPlane, sidecars: List[Sidecar], app_id: str, spec: SandboxSpec
) -> List[SidecarInfo]:
    """Async twin of _create_sidecars."""
    from koyeb.api_async.exceptions import ApiException as AsyncApiException

    infos = []
    for sidecar, payload in zip(
        sidecars, sidecar_service_payloads(sidecars, app_id, spec)
    ):
        try:
            service_id = await cp.create_service(payload)
        except AsyncApiException as e:
            raise SidecarError(f"Failed to create sidecar '{sidecar.name}': {e}") from e
        infos.append(SidecarInfo(sidecar.name, service_id, list(sidecar.ports)))
    return infos


async def _wait_sidecars_async(
    cp: AsyncControlPlane,
    infos: List[SidecarInfo],
    timeout: float,
    poll_interval: float,
) -> None:
    """Async twin of _wait_sidecars."""
    start = time.time()
    interval = min(FAST_POLL_INTERVAL, poll_interval)
    pending = list(infos)
    while True:
        pending = [i for i in pending if not await _sidecar_ready_async(cp, i)]
        if not pending:
            return
        if time.time() - start >= timeout:
            raise _sidecar_timeout_error(pending, timeout)
        await asyncio.sleep(interval)
        interval = _next_poll_interval(time.time() - start, interval, poll_interval)


def validate_port(port: int) -> None:
    """
    Validate that a port number is in the valid range.

    Args:
        port: Port number to validate

    Raises:
        ValueError: If port is not in valid range [1, 65535]
    """
    if not isinstance(port, int) or port < MIN_PORT or port > MAX_PORT:
        raise InvalidPortError(port)


def _resolve_snapshot_reference(
    snapshot: Optional[Union[str, "Snapshot"]],
    api_token: str,
    host: Optional[str],
) -> Tuple[Optional[str], Optional["SnapshotType"]]:
    """Resolve a Snapshot object or snapshot name/ID string to (id, type).

    Async create shares this sync resolution path until snapshot
    operations grow an async twin.
    """
    if snapshot is None:
        return None, None
    if isinstance(snapshot, str):
        from .snapshot import Snapshot, SnapshotType

        try:
            snapshot_obj = Snapshot.get(snapshot, api_token=api_token, host=host)
            return snapshot_obj.id, snapshot_obj.snapshot_type
        except SandboxError:
            try:
                for candidate in Snapshot.list(
                    api_token=api_token, host=host, limit=100
                ):
                    if candidate.name == snapshot:
                        return candidate.id, candidate.snapshot_type
            except SandboxError:
                pass
        # Unresolvable: use the string as-is, defaulting to FILESYSTEM.
        return snapshot, SnapshotType.FILESYSTEM
    return snapshot.id, snapshot.snapshot_type


def _hydrate_sandbox_handle(
    cls, service: "ServiceInfo", deployment: Optional["DeploymentInfo"], api_token, host
) -> "Sandbox":
    """Shared get_from_id handle construction: secret extraction,
    deployment pin, and metadata URL. Raises NoSandboxSecretError when
    the deployment definition carries no SANDBOX_SECRET."""
    secret = deployment.env.get("SANDBOX_SECRET") if deployment else None
    if secret is None:
        raise NoSandboxSecretError(
            f"Sandbox '{service.id}' has no SANDBOX_SECRET in its deployment "
            f"definition — it may not be a Koyeb sandbox service, so the "
            f"executor connection cannot be established."
        )
    sandbox = cls(
        sandbox_id=service.id,
        app_id=service.app_id,
        service_id=service.id,
        name=service.name,
        api_token=api_token,
        sandbox_secret=secret,
        host=host,
    )
    if deployment:
        sandbox._deployment_id = deployment.id
        if deployment.sandbox_url:
            sandbox._sandbox_url = (
                f"{deployment.sandbox_url}/koyeb-sandbox",
                deployment.routing_key,
            )
    return sandbox


class Sandbox:
    """
    Synchronous sandbox for running code on Koyeb infrastructure.
    Provides creation and deletion functionality with proper health polling.
    """

    def __init__(
        self,
        sandbox_id: str,
        app_id: str,
        service_id: str,
        name: Optional[str] = None,
        api_token: Optional[str] = None,
        sandbox_secret: Optional[str] = None,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        host: Optional[str] = None,
        snapshot_id: Optional[str] = None,
    ):
        self.sandbox_id = sandbox_id
        self.app_id = app_id
        self.service_id = service_id
        self.name = name
        self.api_token = api_token
        self.sandbox_secret = sandbox_secret
        self.poll_interval = poll_interval
        self.host = host
        self.snapshot_id = snapshot_id
        # Owned apps are deleted with the sandbox; caller-provided apps keep
        # their unrelated services, so delete() removes only the service.
        self._owns_app = True
        self._created_at = time.time()
        self._sandbox_url: Optional[Tuple[str, Optional[str]]] = None
        self._domain: Optional[str] = None
        self._url: Optional[str] = None
        self._client = None
        self._deployment_id: Optional[str] = None
        self._executor = None
        self._filesystem = None
        self._sidecars: List[SidecarInfo] = []

    @property
    def id(self) -> str:
        """Get the service ID of the sandbox."""
        return self.service_id

    @property
    def sidecars(self) -> List[SidecarInfo]:
        """Sidecars created with this sandbox."""
        return list(self._sidecars)

    def sidecar(self, name: str) -> SidecarInfo:
        """The sidecar called ``name``.

        Raises:
            SidecarError: If this sandbox has no sidecar with that name
        """
        for info in self._sidecars:
            if info.name == name:
                return info
        raise SidecarError(f"Sandbox '{self.name}' has no sidecar '{name}'")

    @classmethod
    def create(
        cls,
        image: str = "koyeb/sandbox",
        name: str = "quick-sandbox",
        wait_ready: bool = True,
        instance_type: str = "micro",
        exposed_port_protocol: Optional[str] = None,
        env: Optional[Dict[str, Any]] = None,
        config_files: Optional[Dict[str, Any]] = None,
        region: Optional[str] = None,
        api_token: Optional[str] = None,
        timeout: int = 300,
        idle_timeout: int = 300,
        enable_tcp_proxy: bool = False,
        privileged: bool = False,
        registry_secret: Optional[str] = None,
        _experimental_enable_light_sleep: bool = False,
        _experimental_deep_sleep_value: int = 3900,
        delete_after_delay: int = 0,
        delete_after_inactivity_delay: int = 0,
        app_id: Optional[str] = None,
        enable_mesh: Optional[bool] = None,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        entrypoint: Optional[List[str]] = None,
        command: Optional[str] = None,
        args: Optional[List[str]] = None,
        host: Optional[str] = None,
        block_network: bool = False,
        outbound_allowlist: Optional[List[str]] = None,
        snapshot: Optional[Union[str, "Snapshot"]] = None,
        sandbox_secret: Optional[str] = None,
        cleanup_on_failure: bool = True,
        mesh_scope: Optional[Union[MeshScope, str]] = None,
        sidecars: Optional[List[Sidecar]] = None,
        service_account_id: Optional[str] = None,
    ) -> Sandbox:
        """
            Create a new sandbox instance.

            Args:
                image: Docker image to use (default: koyeb/sandbox)
                name: Name of the sandbox
                wait_ready: Wait for sandbox to be ready (default: True)
                instance_type: Instance type (default: micro)
                exposed_port_protocol: Protocol to expose ports with ("http" or "http2").
                    If None, defaults to "http".
                    If provided, must be one of "http" or "http2".
                env: Environment variables
                config_files: Config files to create in the sandbox, as a dictionary mapping
                    file paths to file contents. Values can be plain strings (default permissions 0644)
                    or ``ConfigFile`` instances for custom permissions
                    (e.g., {"/etc/myapp/config.yaml": "key: value", "/etc/myapp/cert.pem": ConfigFile(content="...", permissions="0600")})
                region: Region to deploy to. Defaults to KOYEB_REGION env var, or "na" if not set.
                api_token: Koyeb API token (if None, will try to get from KOYEB_API_TOKEN env var)
                timeout: Timeout for sandbox creation in seconds
                idle_timeout: Sleep timeout in seconds. Behavior depends on _experimental_enable_light_sleep:
                    - If _experimental_enable_light_sleep is True: sets light_sleep value (deep_sleep=3900)
                    - If _experimental_enable_light_sleep is False: sets deep_sleep value
                    - If 0: disables scale-to-zero (keep always-on)
                enable_tcp_proxy: If True, enables TCP proxy for direct TCP access to port 3031
                privileged: If True, run the container in privileged mode (default: False)
                registry_secret: Name of a Koyeb secret containing registry credentials for
                    pulling private images. Create the secret via Koyeb dashboard or CLI first.
                _experimental_enable_light_sleep: If True, uses idle_timeout for light_sleep and sets
                    deep_sleep=3900. If False, uses idle_timeout for deep_sleep (default: False)
                delete_after_delay: If >0, automatically delete the sandbox if there was no activity
                    after this many seconds since creation.
                delete_after_inactivity_delay: If >0, automatically delete the sandbox if service sleeps due to inactivity
                    after this many seconds.
                app_id: If provided, create the sandbox service in an existing app instead of creating a new one.
                enable_mesh: Mesh tri-state: None (default) = auto, True = enabled, False = disabled
                mesh_scope: Which services share the sandbox's mesh: MESH_SCOPE_APP,
                    MESH_SCOPE_WORKSPACE or MESH_SCOPE_ORGANIZATION (a MeshScope or its
                    name). None keeps the organization default. Setting a scope turns
                    the mesh on (enable_mesh=False is rejected). Not available on free
                    instances or with a full snapshot.
                sidecars: Trusted helper services to run next to the sandbox,
                    reached from it at http://<name>:<port>. They are created first and,
                    when wait_ready is True, the sandbox is created once they are healthy.
                    They share the sandbox's app (deleted with it) and a private app-scoped
                    mesh. Can't be combined with app_id, snapshot, block_network,
                    outbound_allowlist or enable_mesh=False.
                poll_interval: Time between health checks in seconds when wait_ready is True (default: 0.5)
                entrypoint: Override the default entrypoint of the Docker image (e.g., ["/bin/sh", "-c"])
                command: Override the default command of the Docker image (e.g., "python app.py")
                host: Koyeb API host URL. If not provided, will try to get from KOYEB_API_HOST env var (defaults to https://app.koyeb.com)
                block_network: If True, block all outbound network access from the sandbox
                outbound_allowlist: List of IPs/CIDRs allowed as outbound destinations;
                    all other outbound traffic is blocked. Bare IPs are normalized to
                    /32 (IPv4) or /128 (IPv6). Mutually exclusive with block_network.
                snapshot: Optional. A Snapshot object or snapshot name/ID string to create the sandbox from.
                    If provided, the sandbox will be initialized from this snapshot.
                    Can be either a Snapshot object (e.g., snapshot=my_snapshot) or a snapshot name/ID string (e.g., snapshot="my snapshot").
                sandbox_secret: Optional sandbox secret to use for executor authentication. If not provided, a new one will be generated.
                service_account_id: ID of the service account the sandbox's workload identity runs as.
                    If None, the project's default service account is used. Sidecars always use the default.
                    Can't be changed after creation.

        Returns:
                Sandbox: A new Sandbox instance

        Raises:
                ValueError: If API token is not provided
                SandboxTimeoutError: If wait_ready is True and sandbox does not become ready within timeout
                EgressPolicyError: If both block_network and outbound_allowlist are passed,
                    or an allowlist entry is not a valid IP address or CIDR

        Example:
            >>> # Public image (default)
            >>> sandbox = Sandbox.create()

            >>> # Private image with registry secret
            >>> sandbox = Sandbox.create(
            ...     image="ghcr.io/myorg/myimage:latest",
            ...     registry_secret="my-ghcr-secret"
            ... )

            >>> # Create from a Snapshot object
            >>> from koyeb.sandbox import Snapshot
            >>> snapshot = Snapshot.get("my-snapshot-id")
            >>> sandbox = Sandbox.create(snapshot=snapshot)

            >>> # Create from a snapshot ID string
            >>> sandbox = Sandbox.create(snapshot="my-snapshot-id")

            >>> # Create from a snapshot with custom parameters
            >>> sandbox = Sandbox.create(
            ...     snapshot="my-snapshot-id",
            ...     image="python:3.12",
            ...     instance_type="nano",
            ...     env={"MY_VAR": "value"}
            ... )
        """
        if api_token is None:
            api_token = os.getenv("KOYEB_API_TOKEN")
            if not api_token:
                raise MissingApiTokenError()

        sidecars = prepare_sidecars(
            sidecars,
            name=name,
            app_id=app_id,
            snapshot=snapshot,
            block_network=block_network,
            outbound_allowlist=outbound_allowlist,
            enable_mesh=enable_mesh,
            mesh_scope=mesh_scope,
            delete_after_inactivity_delay=delete_after_inactivity_delay,
            env=env,
        )
        if sidecars:
            enable_mesh = True
            mesh_scope = MeshScope.MESH_SCOPE_APP
            env = {**(env or {}), SIDECARS_ENV: sidecars_env_value(sidecars)}

        snapshot_id, snapshot_type = _resolve_snapshot_reference(
            snapshot, api_token, host
        )
        spec = SandboxSpec(
            name=name,
            image=image,
            instance_type=instance_type,
            exposed_port_protocol=exposed_port_protocol,
            env=env,
            config_files=config_files,
            region=region,
            idle_timeout=idle_timeout,
            enable_tcp_proxy=enable_tcp_proxy,
            privileged=privileged,
            registry_secret=registry_secret,
            enable_light_sleep=_experimental_enable_light_sleep,
            deep_sleep_value=_experimental_deep_sleep_value,
            delete_after_delay=delete_after_delay,
            delete_after_inactivity_delay=delete_after_inactivity_delay,
            enable_mesh=enable_mesh,
            mesh_scope=mesh_scope,
            entrypoint=entrypoint,
            command=command,
            args=args,
            block_network=block_network,
            outbound_allowlist=outbound_allowlist,
            snapshot_id=snapshot_id,
            snapshot_type=snapshot_type,
            service_account_id=service_account_id,
        )

        deadline = time.monotonic() + timeout
        sandbox = cls._create_sync(
            spec,
            api_token=api_token,
            timeout=timeout,
            poll_interval=poll_interval,
            host=host,
            app_id=app_id,
            sandbox_secret=sandbox_secret,
            sidecars=sidecars,
            wait_sidecars=wait_ready,
            cleanup_on_failure=cleanup_on_failure,
        )
        if wait_ready:
            try:
                is_ready = sandbox.wait_ready(
                    timeout=_remaining(deadline) if sidecars else timeout
                )
            except SandboxError as e:
                if cleanup_on_failure:
                    deleted = _cleanup_after_failure(sandbox)
                    outcome = (
                        "The sandbox was deleted."
                        if deleted
                        else "The sandbox could not be deleted and may still exist."
                    )
                    e.args = (f"{e} {outcome}",)
                raise
            if not is_ready:
                if cleanup_on_failure:
                    deleted = _cleanup_after_failure(sandbox)
                    outcome = (
                        "and was deleted"
                        if deleted
                        else "but could not be deleted and may still exist"
                    )
                    raise SandboxTimeoutError(
                        f"Sandbox '{sandbox.name}' did not become ready within {timeout} seconds "
                        f"{outcome}. Create with cleanup_on_failure=False to keep a "
                        f"timed-out sandbox for inspection."
                    )
                raise SandboxTimeoutError(
                    f"Sandbox '{sandbox.name}' did not become ready within {timeout} seconds. "
                    f"The sandbox was created but may not be ready yet. "
                    f"You can check its status with sandbox.is_healthy() or call sandbox.wait_ready() again."
                )

        return sandbox

    @classmethod
    def _create_sync(
        cls,
        spec: "SandboxSpec",
        api_token: Optional[str] = None,
        timeout: int = 300,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        host: Optional[str] = None,
        app_id: Optional[str] = None,
        sandbox_secret: Optional[str] = None,
        sidecars: Optional[List[Sidecar]] = None,
        wait_sidecars: bool = True,
        cleanup_on_failure: bool = True,
    ) -> Sandbox:
        """Create the sandbox service from the spec and return the instance.

        With sidecars, they are created first in the same app and, when
        wait_sidecars is True, the sandbox is created once they are healthy.
        """
        sandbox_secret = spec.apply_sandbox_secret(sandbox_secret)

        cp = SyncControlPlane(get_api_clients(api_token, host))

        created_app = False
        if app_id is None:
            app_id = cp.create_app(spec.app_payload())
            created_app = True

        def _delete_created_app() -> bool:
            """Delete the app this call created; never masks the real error.
            Returns whether it is gone."""
            if not created_app:
                return True
            try:
                cp.delete_app(app_id)
                return True
            except Exception as cleanup_error:
                logger.warning(
                    f"Failed to delete app {app_id} after sandbox creation error: {cleanup_error}"
                )
                return False

        sidecar_infos: List[SidecarInfo] = []
        if sidecars:
            try:
                sidecar_infos = _create_sidecars(cp, sidecars, app_id, spec)
                if wait_sidecars:
                    _wait_sidecars(cp, sidecar_infos, timeout, poll_interval)
            except BaseException as e:
                # A sidecar that ran and failed may be worth inspecting;
                # anything else (including Ctrl-C) cleans up.
                keep = isinstance(e, SidecarError) and not cleanup_on_failure
                deleted = None if keep else _delete_created_app()
                _with_outcome(e, _app_outcome(deleted, app_id))
                raise

        try:
            service_id = cp.create_service(spec.create_service_payload(app_id))
        except ApiException as e:
            deleted = _delete_created_app()
            error = SandboxError(f"Failed to create sandbox '{spec.name}': {e}")
            if sidecars:
                _with_outcome(error, _app_outcome(deleted, app_id))
            raise error from e
        except BaseException as e:
            deleted = _delete_created_app()
            if sidecars:
                _with_outcome(e, _app_outcome(deleted, app_id))
            raise

        sandbox = cls(
            sandbox_id=spec.name,
            app_id=app_id,
            service_id=service_id,
            name=spec.name,
            api_token=api_token,
            sandbox_secret=sandbox_secret,
            poll_interval=poll_interval,
            host=host,
            snapshot_id=spec.snapshot_id,
        )
        sandbox._owns_app = created_app
        sandbox._sidecars = sidecar_infos
        if sidecar_infos and spec.delete_after_delay:
            # Sidecars were created first and the platform counts the delay
            # from each service's creation: extend theirs to the sandbox's.
            sandbox._align_sidecars_after_create(spec.delete_after_delay)
        return sandbox

    @classmethod
    def get_from_id(
        cls,
        id: str,
        api_token: Optional[str] = None,
        host: Optional[str] = None,
    ) -> "Sandbox":
        """
        Get a sandbox by service ID.

        Args:
            id: Service ID of the sandbox
            api_token: Koyeb API token (if None, will try to get from KOYEB_API_TOKEN env var)
            host: Koyeb API host URL. If not provided, will try to get from KOYEB_API_HOST env var (defaults to https://app.koyeb.com)

        Returns:
            Sandbox: The Sandbox instance

        Raises:
            ValueError: If API token is not provided or id is invalid
            SandboxError: If sandbox is not found or retrieval fails
        """
        if api_token is None:
            api_token = os.getenv("KOYEB_API_TOKEN")
            if not api_token:
                raise MissingApiTokenError()

        if not id:
            raise ValueError("id is required")

        cp = SyncControlPlane(get_api_clients(api_token, host))
        service = cp.get_service(id)

        deployment = None
        deployment_id = service.active_deployment_id or service.latest_deployment_id
        if deployment_id:
            try:
                deployment = cp.get_deployment(deployment_id)
            except Exception as e:
                logger.debug(f"Could not get deployment {deployment_id}: {e}")

        sandbox = _hydrate_sandbox_handle(cls, service, deployment, api_token, host)
        if deployment is not None:
            # Raises rather than returning a partial list.
            sandbox._sidecars = _find_sidecars(cp, service, deployment.env)

        if deployment is None or not deployment.sandbox_url:
            try:
                app = cp.get_app(service.app_id)
                if app.domains:
                    sandbox._sandbox_url = (
                        f"https://{app.domains[0]}/koyeb-sandbox",
                        None,
                    )
            except Exception:
                pass

        return sandbox

    @classmethod
    def list(
        cls,
        app_id: Optional[str] = None,
        name: Optional[str] = None,
        api_token: Optional[str] = None,
        host: Optional[str] = None,
    ) -> List["Sandbox"]:
        """
        List sandbox services.

        Paginates services of type SANDBOX (100 per page, mirroring the CLI).
        Returns lazily-connected handles: they carry no executor secret, so
        connected operations raise NoSandboxSecretError — use
        ``Sandbox.get_from_id(handle.id)`` for a connected handle.

        Args:
            app_id: Optional app filter
            name: Optional name filter
            api_token: Koyeb API token (defaults to KOYEB_API_TOKEN env var)
            host: Koyeb API host (defaults to KOYEB_API_HOST env var)

        Returns:
            List[Sandbox]: Lazy handles for every sandbox service
        """
        cp = SyncControlPlane(get_api_clients(api_token, host))
        sandboxes: List["Sandbox"] = []
        limit = 100
        offset = 0
        while True:
            services, count = cp.list_services(
                offset=offset, limit=limit, name=name, app_id=app_id
            )
            for service in services:
                sandboxes.append(
                    cls(
                        sandbox_id=service.id,
                        app_id=service.app_id,
                        service_id=service.id,
                        name=service.name,
                        api_token=api_token,
                        host=host,
                    )
                )
            offset += limit
            if offset >= count:
                break
        return sandboxes

    def snapshot(
        self,
        name: str,
        snapshot_type: Optional["SnapshotType"] = None,
        wait_available: bool = True,
        timeout: int = 600,
    ) -> "Snapshot":
        """
        Create a snapshot of this sandbox.

        Captures the current state of the sandbox's filesystem (and optionally
        running processes for FULL type) so it can be restored later.

        Args:
            name: Name for the snapshot
            snapshot_type: Type of snapshot to create (FILESYSTEM or FULL).
                Defaults to FILESYSTEM.
            wait_available: Whether to wait for snapshot to become available
            timeout: Timeout in seconds for waiting

        Returns:
            Snapshot: The created snapshot object

        Raises:
            SandboxError: If snapshot creation fails
        """
        from .snapshot import Snapshot, SnapshotType

        if snapshot_type is None:
            snapshot_type = SnapshotType.FILESYSTEM

        try:
            from koyeb.api.models.instance_snapshot_type import InstanceSnapshotType
            from koyeb.api.models.create_instance_snapshot_request import (
                CreateInstanceSnapshotRequest,
            )
            from .snapshot import SnapshotStatus

            # Get API clients
            clients = get_api_clients(self.api_token, self.host)

            from koyeb.api.models.instance_status import InstanceStatus

            # Get the first running instance for this service
            instances_reply = clients.instances.list_instances(
                service_id=self.service_id,
                statuses=[
                    InstanceStatus.HEALTHY,
                    InstanceStatus.STARTING,
                    InstanceStatus.ALLOCATING,
                ],
                limit="1",
            )

            if not instances_reply.instances or len(instances_reply.instances) == 0:
                raise SandboxError(
                    f"No running instances found for service {self.service_id}"
                )

            instance = instances_reply.instances[0]
            instance_id = instance.id

            # Map SnapshotType to InstanceSnapshotType
            if snapshot_type == SnapshotType.FILESYSTEM:
                instance_snapshot_type = (
                    InstanceSnapshotType.INSTANCE_SNAPSHOT_TYPE_FILESYSTEM
                )
            else:
                instance_snapshot_type = (
                    InstanceSnapshotType.INSTANCE_SNAPSHOT_TYPE_FULL
                )

            # Create the snapshot via API
            create_request = CreateInstanceSnapshotRequest(
                instance_id=instance_id,
                name=name,
                type=instance_snapshot_type,
            )

            reply = clients.instance_snapshots.create_instance_snapshot(create_request)

            if not reply.instance_snapshot:
                raise SandboxError(
                    "Failed to create snapshot: no snapshot returned from API"
                )

            api_snapshot = reply.instance_snapshot

            # Convert API snapshot to our Snapshot object
            # Include the sandbox_secret so spawned sandboxes can use the same executor
            snapshot = Snapshot._from_instance_api_snapshot(
                api_snapshot,
                self.api_token,
                self.host,
                sandbox_secret=self.sandbox_secret,
            )

            # Wait for snapshot to become available if requested
            if wait_available:
                start_time = time.time()
                while time.time() - start_time < timeout:
                    snapshot.refresh()
                    if snapshot.status == SnapshotStatus.AVAILABLE:
                        break
                    if snapshot.status == SnapshotStatus.FAILED:
                        raise SandboxError(
                            f"Snapshot creation failed: {snapshot.messages}"
                        )
                    time.sleep(self.poll_interval)
                else:
                    raise SandboxTimeoutError(
                        f"Snapshot did not become available within {timeout} seconds"
                    )

            return snapshot

        except Exception as e:
            raise SandboxError(f"Failed to create snapshot: {e}") from e

    @classmethod
    def create_from_snapshot(
        cls,
        snapshot: Union["Snapshot", str],
        name: Optional[str] = None,
        wait_ready: bool = True,
        timeout: int = 300,
        **create_kwargs,
    ) -> "Sandbox":
        """
        Create a new sandbox from a snapshot.

        Args:
            snapshot: Snapshot object or snapshot ID string
            name: Name for the new sandbox
            wait_ready: Whether to wait for sandbox to be ready
            timeout: Timeout in seconds
            **create_kwargs: Additional arguments to pass to create()

        Returns:
            Sandbox: A new sandbox instance
        """
        create_params = {
            "snapshot": snapshot,
            "wait_ready": wait_ready,
            "timeout": timeout,
        }
        if name:
            create_params["name"] = name

        create_params.update(create_kwargs)
        return cls.create(**create_params)

    @classmethod
    def template(
        cls,
        name: str,
        image: str,
        workdir: Optional[str] = None,
        api_token: Optional[str] = None,
        host: Optional[str] = None,
        delete_builder: bool = True,
    ) -> "DeclarativeSnapshot":
        """
        Create a declarative snapshot builder.

        Use this to build a reusable snapshot by declaratively defining
        the sandbox environment (files, packages, etc.) and then building
        a snapshot that can be used to spawn pre-configured sandboxes.

        Args:
            name: Name for the template
            image: Docker image to use
            workdir: Working directory in the sandbox
            api_token: Koyeb API token
            host: Koyeb API host
            delete_builder: Whether to delete the builder sandbox after creating the snapshot (default: True)

        Returns:
            DeclarativeSnapshot: Fluent builder for creating snapshots

        Example:
            snapshot = (
                Sandbox.template("python-ci", image="python:3.12", workdir="/workspace")
                .file("requirements.txt", "pytest\\nrequests")
                .run("pip install -r requirements.txt")
                .build(snapshot_name="python-ci-env")
            )

            sbx = snapshot.spawn(name="test-runner")
        """
        from .snapshot import DeclarativeSnapshot

        return DeclarativeSnapshot(
            name=name,
            image=image,
            workdir=workdir,
            api_token=api_token,
            host=host,
            delete_builder=delete_builder,
        )

    def _resolve_deployment_id(self) -> Optional[str]:
        """Resolve and cache the deployment ID for this sandbox's service."""
        if self._deployment_id is not None:
            return self._deployment_id
        clients = get_api_clients(self.api_token, self.host)
        service_response = clients.services.get_service(self.service_id)
        service = service_response.service
        deployment_id = service.active_deployment_id or service.latest_deployment_id
        if deployment_id:
            self._deployment_id = deployment_id
        return deployment_id

    def _reset_connection_state(self, deployment_id: Optional[str] = None) -> None:
        """
        Drop cached deployment, URL, and client state after a redeployment.

        When known, the new deployment id is pinned so that health checks
        target the replacement rather than the still-active old deployment,
        which _resolve_deployment_id would otherwise prefer via
        service.active_deployment_id.

        Args:
            deployment_id: The new deployment id to pin, or None to force a
                fresh resolution on the next call.
        """
        self._deployment_id = deployment_id
        self._sandbox_url = None
        self._url = None
        self._domain = None
        self._executor = None
        if self._client is not None:
            try:
                self._client.close()
            except Exception:
                pass
            self._client = None

    def _deployment_health(self, deployment: "DeploymentInfo") -> bool:
        """Shared health classification and URL caching for both twins."""
        classification = classify_deployment_status(deployment.status)
        if classification == "terminal_failure":
            status_value = getattr(deployment.status, "value", deployment.status)
            raise SandboxDeploymentError(self.name, status_value)
        is_healthy = classification == "ready"
        if is_healthy and self._sandbox_url is None and deployment.sandbox_url:
            self._sandbox_url = (
                f"{deployment.sandbox_url}/koyeb-sandbox",
                deployment.routing_key,
            )
        return is_healthy

    def _tcp_proxy_ready(self, deployment: "DeploymentInfo") -> bool:
        """True when the deployment exposes the 3031 TCP proxy publicly."""
        for port in deployment.proxy_ports:
            if port["port"] == 3031 and port["host"] and port["public_port"]:
                return True
        return False

    def _is_deployment_healthy(self) -> bool:
        """
        Check if the sandbox deployment status is HEALTHY via the API.
        When the deployment becomes healthy, also caches the sandbox URL
        from deployment metadata if available.

        Returns:
            bool: True if the deployment status is HEALTHY, False otherwise

        Raises:
            SandboxDeploymentError: If the deployment has reached a terminal error state
        """
        try:
            deployment_id = self._resolve_deployment_id()
            if not deployment_id:
                return False
            cp = SyncControlPlane(get_api_clients(self.api_token, self.host))
            deployment = cp.get_deployment(deployment_id)
            return self._deployment_health(deployment)
        except SandboxDeploymentError:
            raise
        except Exception as e:
            logger.debug(f"Could not get deployment for service {self.service_id}: {e}")
            return False

    def wait_ready(
        self,
        timeout: int = DEFAULT_INSTANCE_WAIT_TIMEOUT,
        poll_interval: Optional[float] = None,
    ) -> bool:
        """
        Wait for sandbox to become ready with exponential backoff polling.

        First waits for the deployment status to become HEALTHY, then polls the
        sandbox health endpoint to confirm the executor is responsive.

        Polls every 0.1s for the first 10s, then doubles the interval each
        time up to poll_interval.

        Args:
            timeout: Maximum time to wait in seconds
            poll_interval: Maximum time between health checks in seconds (defaults to instance poll_interval)

        Returns:
            bool: True if sandbox became ready, False if timeout
        """
        if poll_interval is None:
            poll_interval = self.poll_interval
        start_time = time.time()
        deployment_healthy = False
        current_interval = min(FAST_POLL_INTERVAL, poll_interval)

        while time.time() - start_time < timeout:
            # First, wait for the deployment to be healthy before sending traffic
            if not deployment_healthy:
                deployment_healthy = self._is_deployment_healthy()
                if not deployment_healthy:
                    time.sleep(current_interval)
                    current_interval = _next_poll_interval(
                        time.time() - start_time, current_interval, poll_interval
                    )
                    continue

            # Deployment is already confirmed healthy above, skip redundant
            # _is_deployment_healthy() check and go straight to executor health
            if self._check_executor_health():
                return True

            time.sleep(current_interval)
            current_interval = _next_poll_interval(
                time.time() - start_time, current_interval, poll_interval
            )

        return False

    def wait_tcp_proxy_ready(
        self,
        timeout: int = DEFAULT_INSTANCE_WAIT_TIMEOUT,
        poll_interval: Optional[float] = None,
    ) -> bool:
        """
        Wait for TCP proxy to become ready and available.

        Polls the deployment metadata with exponential backoff until the TCP proxy
        information is available. Starts at 0.1s intervals, doubling up to poll_interval.

        Args:
            timeout: Maximum time to wait in seconds
            poll_interval: Maximum time between checks in seconds (defaults to instance poll_interval)

        Returns:
            bool: True if TCP proxy became ready, False if timeout
        """
        if poll_interval is None:
            poll_interval = self.poll_interval
        start_time = time.time()
        current_interval = 0.1

        while time.time() - start_time < timeout:
            tcp_proxy_info = self.get_tcp_proxy_info()
            if tcp_proxy_info is not None:
                return True

            time.sleep(current_interval)
            current_interval = min(current_interval * 2, poll_interval)

        return False

    def delete(self) -> None:
        """Delete the sandbox instance.

        Deletes the whole app for SDK-created sandboxes; only the service
        when the sandbox lives in a caller-provided app.
        """
        cp = SyncControlPlane(get_api_clients(self.api_token, self.host))
        if self._owns_app:
            cp.delete_app(self.app_id)
        else:
            # Caller-provided app: deleting it would destroy unrelated services.
            cp.delete_service(self.service_id)

    def _get_url_and_header_from_metadata(self) -> Optional[Tuple[str, str]]:
        """
        Get the public url of the sandbox and the routing key to use to reach it.
        """
        try:
            from koyeb.api.exceptions import ApiException

            deployment_id = self._resolve_deployment_id()
            if not deployment_id:
                return None

            from .clients import get_api_clients

            clients = get_api_clients(self.api_token, self.host)
            deployment = clients.deployments.get_deployment(deployment_id)
            metadata = deployment.deployment.metadata
            if metadata and metadata.sandbox:
                return metadata.sandbox.public_url, metadata.sandbox.routing_key
            return None

        except (NotFoundException, ApiException, Exception):
            return None

    def _get_domain(self) -> Optional[str]:
        """
        Internal method to get the public domain of the sandbox.

        Returns the domain name (e.g., "app-name-org.koyeb.app") without protocol or path.

        Returns:
            Optional[str]: The domain name or None if unavailable
        """
        try:
            from koyeb.api.exceptions import ApiException

            if not self.app_id:
                return None

            from .clients import get_api_clients

            clients = get_api_clients(self.api_token, self.host)
            app_response = clients.apps.get_app(self.app_id)
            app = app_response.app
            if hasattr(app, "domains") and app.domains:
                # Use the first public domain
                return app.domains[0].name
            return None
        except (NotFoundException, ApiException, Exception):
            return None

    def _get_url(self) -> Optional[str]:
        """
        Get the public URL of the sandbox with protocol.

        Returns the full URL (e.g., "https://app-name-org.koyeb.app/r/routing_key/" or
        "https://app-name-org.koyeb.app").

        Returns:
            Optional[str]: The full URL or None if unavailable
        """
        if self._url is None:
            url_data = self._get_url_and_header_from_metadata()
            if url_data:
                self._url = f"{url_data[0]}/r/{url_data[1]}/"
                return self._url

            domain = self._get_domain()
            if domain:
                self._url = f"https://{domain}"
        return self._url

    def get_domain(self) -> Optional[str]:
        """
        Get the public domain of the sandbox.

        Returns the domain (e.g., "app-name-org.koyeb.app/r/routing_key/" or
        "app-name-org.koyeb.app") without protocol. To get the full URL with protocol,
        use sandbox._get_url()

        Returns:
            Optional[str]: The domain or None if unavailable
        """
        url = self._get_url()
        if url:
            if url.startswith("https://"):
                return url[8:]
            elif url.startswith("http://"):
                return url[7:]
        return url

    def get_tcp_proxy_info(self) -> Optional[tuple[str, int]]:
        """
        Get the TCP proxy host and port for the sandbox.

        Returns the TCP proxy host and port as a tuple (host, port) for direct TCP access to port 3031.
        This is only available if enable_tcp_proxy=True was set when creating the sandbox.

        Returns:
            Optional[tuple[str, int]]: A tuple of (host, port) or None if unavailable
        """
        try:
            from koyeb.api.exceptions import ApiException

            from .clients import get_api_clients

            clients = get_api_clients(self.api_token, self.host)
            services_api = clients.services
            service_response = services_api.get_service(self.service_id)
            service = service_response.service

            if not service.active_deployment_id:
                return None

            # Get the active deployment
            deployments_api = DeploymentsApi()
            deployments_api.api_client = services_api.api_client
            deployment_response = deployments_api.get_deployment(
                service.active_deployment_id
            )
            deployment = deployment_response.deployment

            if not deployment.metadata or not deployment.metadata.proxy_ports:
                return None

            # Find the proxy port for port 3031
            for proxy_port in deployment.metadata.proxy_ports:
                if (
                    proxy_port.port == 3031
                    and proxy_port.host
                    and proxy_port.public_port
                ):
                    return (proxy_port.host, proxy_port.public_port)

            return None
        except (NotFoundException, ApiException, Exception):
            return None

    def _get_sandbox_url(self) -> Optional[Tuple[str, Optional[str]]]:
        """
        Internal method to get the sandbox URL for health checks and client initialization.
        Caches the URL after first retrieval.

        Returns:
            str: the public url where to reach the sandbox
            Optional[str]: the routing key to use to reach the sandbox, if needed
        """
        if self._sandbox_url is None:
            url_data = self._get_url_and_header_from_metadata()
            if url_data:
                self._sandbox_url = (f"{url_data[0]}/koyeb-sandbox", url_data[1])
                return self._sandbox_url

            domain = self._get_domain()
            if domain:
                self._sandbox_url = (f"https://{domain}/koyeb-sandbox", None)
        return self._sandbox_url

    def _get_conn_info(self) -> ConnectionInfo:
        """
        Internal method to get the parameters needed to connect to the sandbox.
        KOYEB_SANDBOX_GATEWAY_URL, when set, replaces the gateway URL.

        Returns:
            ConnectionInfo: the information needed to connect to the sandbox

        Raises:
            SandboxError: If the sandbox URL is not available.
        """
        url = self._get_sandbox_url()
        if url is None:
            raise SandboxError(
                "Sandbox URL is not available (the sandbox may no longer exist)"
            )
        sandbox_url, routing_key = url
        gateway_url = os.getenv("KOYEB_SANDBOX_GATEWAY_URL")
        if gateway_url:
            # Full override of the gateway the API advertises, like
            # KOYEB_API_HOST for the API (e.g. an in-cluster Service).
            sandbox_url = f"{gateway_url.rstrip('/')}/koyeb-sandbox"
        return ConnectionInfo(sandbox_url, routing_key, self.sandbox_secret)

    def _get_client(self) -> "SandboxClient":  # type: ignore[name-defined]
        """
        Get or create SandboxClient instance with validation.

        Returns:
            SandboxClient: Configured client instance

        Raises:
            SandboxError: If sandbox URL or secret is not available
        """
        if self._client is None:
            self._client = create_sandbox_client(self._get_conn_info())
        return self._client

    def _check_response_error(self, response: Dict, operation: str) -> None:
        """
        Check if a response indicates an error and raise SandboxError if so.

        Args:
            response: The response dictionary to check
            operation: Description of the operation (e.g., "expose port 8080")

        Raises:
            SandboxError: If response indicates failure
        """
        if not response.get("success", False):
            error_msg = response.get("error", "Unknown error")
            raise SandboxError(f"Failed to {operation}: {error_msg}")

    def _check_executor_health(self) -> bool:
        """Check if the sandbox executor is responsive. Assumes deployment is already healthy."""
        try:
            client = self._get_client()
            health_response = client.health()
            if isinstance(health_response, dict):
                status = health_response.get("status", "").lower()
                return status in ["ok", "healthy", "ready"]
            return True  # If we got a response, consider it healthy
        except Exception:
            return False

    def is_healthy(self) -> bool:
        """Check if sandbox is healthy and ready for operations.

        Raises SandboxDeploymentError when the deployment reached a terminal
        state (e.g. STOPPED) — classification fails closed.
        """
        # Check deployment status first to avoid sending traffic to a non-ready sandbox
        if not self._is_deployment_healthy():
            return False

        return self._check_executor_health()

    @property
    def filesystem(self) -> "SandboxFilesystem":
        """Get filesystem operations interface"""
        if self._filesystem is None:
            from .filesystem import SandboxFilesystem

            self._filesystem = SandboxFilesystem(self)
        return self._filesystem

    @property
    def exec(self) -> "SandboxExecutor":
        """Get command execution interface"""
        if self._executor is None:
            from .exec import SandboxExecutor

            self._executor = SandboxExecutor(self)
        return self._executor

    def expose_port(self, port: int) -> ExposedPort:
        """
        Expose a port to external connections via TCP proxy.

        Binds the specified internal port to the TCP proxy, allowing external
        connections to reach services running on that port inside the sandbox.
        Automatically unbinds any existing port before binding the new one.

        Args:
            port: The internal port number to expose (must be a valid port number between 1 and 65535)

        Returns:
            ExposedPort: An object with `port` and `exposed_at` attributes:
                - port: The exposed port number
                - exposed_at: The full URL with https:// protocol (e.g., "https://app-name-org.koyeb.app")

        Raises:
            ValueError: If port is not in valid range [1, 65535]
            SandboxError: If the port binding operation fails

        Notes:
            - Only one port can be exposed at a time
            - Any existing port binding is automatically unbound before binding the new port
            - The port must be available and accessible within the sandbox environment
            - The TCP proxy is accessed via get_tcp_proxy_info() which returns (host, port)

        Example:
            >>> result = sandbox.expose_port(8080)
            >>> result.port
            8080
            >>> result.exposed_at
            'https://app-name-org.koyeb.app'
        """
        validate_port(port)
        client = self._get_client()
        try:
            # Always unbind any existing port first
            try:
                client.unbind_port()
            except Exception as e:
                # Ignore errors when unbinding - it's okay if no port was bound
                logger.debug(f"Error unbinding existing port (this is okay): {e}")
                pass

            # Now bind the new port
            response = client.bind_port(port)
            self._check_response_error(response, f"expose port {port}")

            # Get URL for exposed_at
            url = self._get_url()
            if not url:
                raise SandboxError("URL not available for exposed port")

            # Return the port from response if available, otherwise use the requested port
            exposed_port = int(response.get("port", port))
            exposed_at = url
            return ExposedPort(port=exposed_port, exposed_at=exposed_at)
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to expose port {port}: {str(e)}") from e

    def unexpose_port(self) -> None:
        """
        Unexpose a port from external connections.

        Removes the TCP proxy port binding, stopping traffic forwarding to the
        previously bound port.

        Raises:
            SandboxError: If the port unbinding operation fails

        Notes:
            - After unexposing, the TCP proxy will no longer forward traffic
            - Safe to call even if no port is currently bound
        """
        client = self._get_client()
        try:
            response = client.unbind_port()
            self._check_response_error(response, "unexpose port")
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to unexpose port: {str(e)}") from e

    def launch_process(
        self, cmd: str, cwd: Optional[str] = None, env: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Launch a background process in the sandbox.

        Starts a long-running background process that continues executing even after
        the method returns. Use this for servers, workers, or other long-running tasks.

        Args:
            cmd: The shell command to execute as a background process
            cwd: Optional working directory for the process
            env: Optional environment variables to set/override for the process

        Returns:
            str: The unique process ID (UUID string) that can be used to manage the process

        Raises:
            SandboxError: If the process launch fails

        Example:
            >>> process_id = sandbox.launch_process("python -u server.py")
            >>> print(f"Started process: {process_id}")
        """
        client = self._get_client()
        try:
            response = client.start_process(cmd, cwd, env)
            # Check for process ID - if it exists, the process was launched successfully
            process_id = response.get("id")
            if process_id:
                return process_id
            # If no ID, check for explicit error
            error_msg = response.get("error", response.get("message", "Unknown error"))
            raise SandboxError(f"Failed to launch process: {error_msg}")
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to launch process: {str(e)}") from e

    def kill_process(self, process_id: str) -> None:
        """
        Kill a background process by its ID.

        Terminates a running background process. This sends a SIGTERM signal to the process,
        allowing it to clean up gracefully. If the process doesn't terminate within a timeout,
        it will be forcefully killed with SIGKILL.

        Args:
            process_id: The unique process ID (UUID string) to kill

        Raises:
            SandboxError: If the process kill operation fails

        Example:
            >>> sandbox.kill_process("550e8400-e29b-41d4-a716-446655440000")
        """
        client = self._get_client()
        try:
            response = client.kill_process(process_id)
            self._check_response_error(response, f"kill process {process_id}")
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to kill process {process_id}: {str(e)}") from e

    def list_processes(self) -> List[ProcessInfo]:
        """
        List all background processes.

        Returns information about all currently running and recently completed background
        processes. This includes both active processes and processes that have completed
        (which remain in memory until server restart).

        Returns:
            List[ProcessInfo]: List of process objects, each containing:
                - id: Process ID (UUID string)
                - command: The command that was executed
                - status: Process status (e.g., "running", "completed")
                - pid: OS process ID (if running)
                - exit_code: Exit code (if completed)
                - started_at: ISO 8601 timestamp when process started
                - completed_at: ISO 8601 timestamp when process completed (if applicable)

        Raises:
            SandboxError: If listing processes fails

        Example:
            >>> processes = sandbox.list_processes()
            >>> for process in processes:
            ...     print(f"{process.id}: {process.command} - {process.status}")
        """
        client = self._get_client()
        try:
            response = client.list_processes()
            processes_data = response.get("processes", [])
            return [ProcessInfo(**process) for process in processes_data]
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to list processes: {str(e)}") from e

    def kill_all_processes(self) -> int:
        """
        Kill all running background processes.

        Convenience method that lists all processes and kills them all. This is useful
        for cleanup operations.

        Returns:
            int: The number of processes that were killed

        Raises:
            SandboxError: If listing or killing processes fails

        Example:
            >>> count = sandbox.kill_all_processes()
            >>> print(f"Killed {count} processes")
        """
        processes = self.list_processes()
        killed_count = 0
        for process in processes:
            process_id = process.id
            status = process.status
            # Only kill running processes
            if process_id and status == "running":
                try:
                    self.kill_process(process_id)
                    killed_count += 1
                except SandboxError:
                    # Continue killing other processes even if one fails
                    pass
        return killed_count

    def update_lifecycle(
        self,
        delete_after_delay: Optional[int] = None,
        delete_after_inactivity: Optional[int] = None,
    ) -> None:
        """
        Update the sandbox's life cycle settings.

        Args:
            delete_after_delay: If >0, automatically delete the sandbox if there was no activity
                after this many seconds since creation.
            delete_after_inactivity: If >0, automatically delete the sandbox if service sleeps due to inactivity
                after this many seconds.

        Raises:
            SandboxError: If updating life cycle fails

        With sidecars, the sidecars are updated first, so they expire with
        the sandbox (without redeploying them), and delete_after_inactivity
        is rejected: sidecars never sleep, so they would outlive the
        sandbox. The sidecars are read from the sandbox's current
        deployment, so this also works on handles from list().

        Example:
            >>> sandbox.update_life_cycle(delete_after_delay=600, delete_after_inactivity=300)
        """
        if self._sidecars and delete_after_inactivity:
            raise SidecarError(INACTIVITY_WITH_SIDECARS)
        try:
            clients = get_api_clients(self.api_token, self.host)
            services_api = clients.services
            deployments_api = clients.deployments
            service_response = services_api.get_service(self.service_id)
            service = service_response.service

            if not service:
                raise SandboxError("Sandbox service not found")

            deployment_response = deployments_api.get_deployment(
                service.latest_deployment_id
            )
            deployment = deployment_response.deployment

            sidecars = self._lifecycle_sidecars(deployment)
            if sidecars and delete_after_inactivity:
                raise SidecarError(INACTIVITY_WITH_SIDECARS)
            if sidecars and delete_after_delay is not None:
                self._update_sidecars_delete_after(
                    clients, sidecars, delete_after_delay, service.created_at
                )

            # Update life cycle settings
            life_cycle = service.life_cycle or ServiceLifeCycle()
            if delete_after_delay is not None:
                life_cycle.delete_after_create = delete_after_delay
            if delete_after_inactivity is not None:
                life_cycle.delete_after_sleep = delete_after_inactivity

            # Send update request and pin the replacement deployment: the
            # update redeploys, and wait_ready() must poll the new deployment.
            # The lifecycle is already applied, so a failed id lookup must not
            # surface as an update failure.
            reply = services_api.update_service(
                id=self.service_id,
                service=UpdateService(
                    definition=deployment.definition,
                    life_cycle=life_cycle,
                ),
            )
            new_deployment_id = (
                reply.service.latest_deployment_id
                if reply is not None and reply.service is not None
                else None
            )
            if not new_deployment_id:
                try:
                    new_deployment_id = services_api.get_service(
                        id=self.service_id
                    ).service.latest_deployment_id
                except Exception as e:
                    logger.debug(
                        f"Could not resolve new deployment id for service {self.service_id}: {e}"
                    )
            self._reset_connection_state(new_deployment_id)
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to update life cycle: {str(e)}") from e

    def _align_sidecars_after_create(self, delay: int) -> None:
        """Best effort: a failure only logs, the sidecars then expire a few
        seconds before the sandbox."""
        try:
            clients = get_api_clients(self.api_token, self.host)
            created = SyncControlPlane(clients).get_service(self.service_id).created_at
            self._update_sidecars_delete_after(clients, self._sidecars, delay, created)
        except Exception as e:
            logger.warning(f"Could not align sidecar expiry with the sandbox: {e}")

    def _lifecycle_sidecars(self, deployment: Any) -> List[SidecarInfo]:
        """The sidecars to keep in step: from the live deployment's
        KOYEB_SIDECARS (covers list() handles and stale handles)."""
        env = {e.key: e.value for e in (deployment.definition.env or [])}
        if not env.get(SIDECARS_ENV):
            return list(self._sidecars)
        cp = SyncControlPlane(get_api_clients(self.api_token, self.host))
        info = cp.get_service(self.service_id)
        sidecars = _find_sidecars(cp, info, env)
        self._sidecars = sidecars
        return sidecars

    def _update_sidecars_delete_after(
        self,
        clients: Any,
        sidecars: List[SidecarInfo],
        delay: int,
        sandbox_created_at: Any,
    ) -> None:
        """Set each sidecar's delete_after_create so it expires with the
        sandbox, as a life-cycle-only update. Skips sidecars already set:
        an update that changes nothing would redeploy them."""
        cp = SyncControlPlane(clients)
        failed = []
        for info in sidecars:
            try:
                current = cp.get_service(info.service_id)
                target = aligned_delete_after(
                    delay, sandbox_created_at, current.created_at
                )
                if (current.delete_after_create or 0) == target:
                    continue
                clients.services.update_service(
                    id=info.service_id,
                    service=UpdateService(
                        life_cycle=ServiceLifeCycle(delete_after_create=target)
                    ),
                    update_mask="life_cycle.delete_after_create",
                )
            except Exception as e:
                logger.debug(f"Sidecar '{info.name}' life cycle update failed: {e}")
                failed.append(info.name)
        if failed:
            raise SidecarError(
                "Nothing was changed on the sandbox: the life cycle of sidecar "
                + ", ".join(f"'{n}'" for n in failed)
                + " could not be updated. Retry update_lifecycle."
            )

    def update_network_policy(
        self,
        block_network: bool = False,
        outbound_allowlist: Optional[List[str]] = None,
    ) -> None:
        """
        Update the sandbox's network policy.

        Warning: applying a new network policy triggers a redeployment of the
        sandbox service. The sandbox is restarted and any in-memory or
        non-persisted state is lost. This method does not wait for the
        redeployment to finish; it repoints the sandbox at the new deployment
        and clears cached connection state, so call wait_ready() afterwards to
        block until the replacement deployment is healthy before issuing further
        operations.

        Args:
            block_network: If True, block all outbound network access from the sandbox
            outbound_allowlist: List of IPs/CIDRs allowed as outbound destinations;
                all other outbound traffic is blocked. Bare IPs are normalized to
                /32 (IPv4) or /128 (IPv6). Mutually exclusive with block_network.

        With both arguments unset, the network policy is reset to the
        platform default (unrestricted outbound access).

        Raises:
            EgressPolicyError: If both block_network and outbound_allowlist are
                passed, or an allowlist entry is not a valid IP address or CIDR
            SandboxError: If updating the network policy fails

        Example:
            >>> sandbox.update_network_policy(block_network=True)
            >>> sandbox.update_network_policy(outbound_allowlist=["10.0.0.0/8", "1.2.3.4"])
            >>> sandbox.update_network_policy()  # reset to unrestricted
        """
        if self._sidecars and (block_network or outbound_allowlist is not None):
            raise SidecarError(EGRESS_WITH_SIDECARS)
        network_policy = build_network_policy(block_network, outbound_allowlist)
        if network_policy is None:
            network_policy = NetworkPolicy(
                egress=EgressPolicy(mode=EgressPolicyMode.EGRESS_POLICY_MODE_DEFAULT)
            )
        try:
            cp = SyncControlPlane(get_api_clients(self.api_token, self.host))
            service = cp.get_service(self.service_id)
            definition = cp.deployment_definition(service.latest_deployment_id)
            if (block_network or outbound_allowlist is not None) and _lists_sidecars(
                definition
            ):
                # Covers handles that don't know their sidecars (list()).
                raise SidecarError(EGRESS_WITH_SIDECARS)
            definition["network_policy"] = _keep_mesh(
                network_policy.to_dict(), definition.get("network_policy")
            )

            # Pin the sandbox to the new deployment so wait_ready() polls
            # the replacement; a failed id lookup must not surface as an
            # update failure.
            new_deployment_id = cp.update_service(self.service_id, definition)
            if not new_deployment_id:
                try:
                    new_deployment_id = cp.get_service(
                        self.service_id
                    ).latest_deployment_id
                except Exception as e:
                    logger.debug(
                        f"Could not resolve new deployment id for service {self.service_id}: {e}"
                    )
            self._reset_connection_state(new_deployment_id)
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to update network policy: {str(e)}") from e

    def __enter__(self) -> "Sandbox":
        """Context manager entry - returns self."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit - automatically deletes the sandbox."""
        try:
            # Clean up client if it exists
            if self._client is not None:
                self._client.close()
            self.delete()
        except Exception as e:
            logger.warning(f"Error during sandbox cleanup: {e}")


class AsyncSandbox(Sandbox):
    """
    Async sandbox for running code on Koyeb infrastructure.
    Inherits from Sandbox and provides native async implementations.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._async_client = None

    def _get_async_client(self) -> "AsyncSandboxClient":
        """Get or create AsyncSandboxClient instance.

        Raises:
            SandboxError: If the sandbox URL is not available.
        """
        if self._async_client is None:
            from .clients import create_async_sandbox_client

            self._async_client = create_async_sandbox_client(self._get_conn_info())
        return self._async_client

    @classmethod
    async def get_from_id(
        cls,
        id: str,
        api_token: Optional[str] = None,
        host: Optional[str] = None,
    ) -> "AsyncSandbox":
        """
        Get a sandbox by service ID asynchronously.

        Args:
            id: Service ID of the sandbox
            api_token: Koyeb API token (if None, will try to get from KOYEB_API_TOKEN env var)
            host: Koyeb API host URL. If not provided, will try to get from KOYEB_API_HOST env var (defaults to https://app.koyeb.com)

        Returns:
            AsyncSandbox: The AsyncSandbox instance

        Raises:
            ValueError: If API token is not provided or id is invalid
            SandboxError: If sandbox is not found or retrieval fails
        """
        if api_token is None:
            api_token = os.getenv("KOYEB_API_TOKEN")
            if not api_token:
                raise MissingApiTokenError()

        if not id:
            raise ValueError("id is required")

        cp = AsyncControlPlane(get_async_api_clients(api_token, host))
        service = await cp.get_service(id)

        deployment = None
        deployment_id = service.active_deployment_id or service.latest_deployment_id
        if deployment_id:
            try:
                deployment = await cp.get_deployment(deployment_id)
            except Exception as e:
                logger.debug(f"Could not get deployment {deployment_id}: {e}")

        sandbox = _hydrate_sandbox_handle(cls, service, deployment, api_token, host)
        if deployment is not None:
            sandbox._sidecars = await _find_sidecars_async(cp, service, deployment.env)

        if deployment is None or not deployment.sandbox_url:
            try:
                app = await cp.get_app(service.app_id)
                if app.domains:
                    sandbox._sandbox_url = (
                        f"https://{app.domains[0]}/koyeb-sandbox",
                        None,
                    )
            except Exception:
                pass

        return sandbox

    @classmethod
    async def create(
        cls,
        image: str = "koyeb/sandbox",
        name: str = "quick-sandbox",
        wait_ready: bool = True,
        instance_type: str = "micro",
        exposed_port_protocol: Optional[str] = None,
        env: Optional[Dict[str, Any]] = None,
        config_files: Optional[Dict[str, Any]] = None,
        region: Optional[str] = None,
        api_token: Optional[str] = None,
        timeout: int = 300,
        idle_timeout: int = 300,
        enable_tcp_proxy: bool = False,
        privileged: bool = False,
        registry_secret: Optional[str] = None,
        _experimental_enable_light_sleep: bool = False,
        _experimental_deep_sleep_value: int = 3900,
        delete_after_delay: int = 0,
        delete_after_inactivity_delay: int = 0,
        app_id: Optional[str] = None,
        enable_mesh: Optional[bool] = None,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        entrypoint: Optional[List[str]] = None,
        command: Optional[str] = None,
        args: Optional[List[str]] = None,
        host: Optional[str] = None,
        block_network: bool = False,
        outbound_allowlist: Optional[List[str]] = None,
        snapshot: Optional[Union[str, "Snapshot"]] = None,
        sandbox_secret: Optional[str] = None,
        cleanup_on_failure: bool = True,
        mesh_scope: Optional[Union[MeshScope, str]] = None,
        sidecars: Optional[List[Sidecar]] = None,
        service_account_id: Optional[str] = None,
    ) -> AsyncSandbox:
        """
            Create a new sandbox instance with async support.

            Args:
                image: Docker image to use (default: koyeb/sandbox)
                name: Name of the sandbox
                wait_ready: Wait for sandbox to be ready (default: True)
                instance_type: Instance type (default: micro)
                exposed_port_protocol: Protocol to expose ports with ("http" or "http2").
                    If None, defaults to "http".
                    If provided, must be one of "http" or "http2".
                env: Environment variables
                config_files: Config files to create in the sandbox, as a dictionary mapping
                    file paths to file contents. Values can be plain strings (default permissions 0644)
                    or ``ConfigFile`` instances for custom permissions
                    (e.g., {"/etc/myapp/config.yaml": "key: value", "/etc/myapp/cert.pem": ConfigFile(content="...", permissions="0600")})
                region: Region to deploy to. Defaults to KOYEB_REGION env var, or "na" if not set.
                api_token: Koyeb API token (if None, will try to get from KOYEB_API_TOKEN env var)
                timeout: Timeout for sandbox creation in seconds
                idle_timeout: Sleep timeout in seconds. Behavior depends on _experimental_enable_light_sleep:
                    - If _experimental_enable_light_sleep is True: sets light_sleep value (deep_sleep uses _experimental_deep_sleep_value)
                    - If _experimental_enable_light_sleep is False: sets deep_sleep value
                    - If 0: disables scale-to-zero (keep always-on)
                enable_tcp_proxy: If True, enables TCP proxy for direct TCP access to port 3031
                privileged: If True, run the container in privileged mode (default: False)
                registry_secret: Name of a Koyeb secret containing registry credentials for
                    pulling private images. Create the secret via Koyeb dashboard or CLI first.
                _experimental_enable_light_sleep: If True, uses idle_timeout for light_sleep and configurable
                    deep_sleep (default: False)
                _experimental_deep_sleep_value: Number of seconds for deep sleep when light sleep is enabled (default: 3900).
                    Only used if _experimental_enable_light_sleep is True
                delete_after_delay: If >0, automatically delete the sandbox if there was no activity
                    after this many seconds since creation.
                delete_after_inactivity_delay: If >0, automatically delete the sandbox if service sleeps due to inactivity
                    after this many seconds.
                app_id: If provided, create the sandbox service in an existing app instead of creating a new one.
                enable_mesh: Mesh tri-state: None (default) = auto, True = enabled, False = disabled
                mesh_scope: Which services share the sandbox's mesh: MESH_SCOPE_APP,
                    MESH_SCOPE_WORKSPACE or MESH_SCOPE_ORGANIZATION (a MeshScope or its
                    name). None keeps the organization default. Setting a scope turns
                    the mesh on (enable_mesh=False is rejected). Not available on free
                    instances or with a full snapshot.
                sidecars: Trusted helper services to run next to the sandbox,
                    reached from it at http://<name>:<port>. They are created first and,
                    when wait_ready is True, the sandbox is created once they are healthy.
                    They share the sandbox's app (deleted with it) and a private app-scoped
                    mesh. Can't be combined with app_id, snapshot, block_network,
                    outbound_allowlist or enable_mesh=False.
                poll_interval: Time between health checks in seconds when wait_ready is True (default: 0.5)
                entrypoint: Override the default entrypoint of the Docker image (e.g., ["/bin/sh", "-c"])
                command: Override the default command of the Docker image (e.g., "python app.py")
                host: Koyeb API host URL. If not provided, will try to get from KOYEB_API_HOST env var (defaults to https://app.koyeb.com)
                block_network: If True, block all outbound network access from the sandbox
                outbound_allowlist: List of IPs/CIDRs allowed as outbound destinations;
                    all other outbound traffic is blocked. Bare IPs are normalized to
                    /32 (IPv4) or /128 (IPv6). Mutually exclusive with block_network.
                snapshot: Optional. A Snapshot object or snapshot name/ID string to create the sandbox from.
                    If provided, the sandbox will be initialized from this snapshot.
                    Can be either a Snapshot object (e.g., snapshot=my_snapshot) or a snapshot name/ID string (e.g., snapshot="my snapshot").
                sandbox_secret: Optional sandbox secret to use for executor authentication. If not provided, a new one will be generated.
                service_account_id: ID of the service account the sandbox's workload identity runs as.
                    If None, the project's default service account is used. Sidecars always use the default.
                    Can't be changed after creation.

        Returns:
                AsyncSandbox: A new AsyncSandbox instance

        Raises:
                ValueError: If API token is not provided
                SandboxTimeoutError: If wait_ready is True and sandbox does not become ready within timeout
                EgressPolicyError: If both block_network and outbound_allowlist are passed,
                    or an allowlist entry is not a valid IP address or CIDR
        """
        if api_token is None:
            api_token = os.getenv("KOYEB_API_TOKEN")
            if not api_token:
                raise MissingApiTokenError()

        sidecars = prepare_sidecars(
            sidecars,
            name=name,
            app_id=app_id,
            snapshot=snapshot,
            block_network=block_network,
            outbound_allowlist=outbound_allowlist,
            enable_mesh=enable_mesh,
            mesh_scope=mesh_scope,
            delete_after_inactivity_delay=delete_after_inactivity_delay,
            env=env,
        )
        if sidecars:
            enable_mesh = True
            mesh_scope = MeshScope.MESH_SCOPE_APP
            env = {**(env or {}), SIDECARS_ENV: sidecars_env_value(sidecars)}

        snapshot_id, snapshot_type = _resolve_snapshot_reference(
            snapshot, api_token, host
        )
        spec = SandboxSpec(
            name=name,
            image=image,
            instance_type=instance_type,
            exposed_port_protocol=exposed_port_protocol,
            env=env,
            config_files=config_files,
            region=region,
            idle_timeout=idle_timeout,
            enable_tcp_proxy=enable_tcp_proxy,
            privileged=privileged,
            registry_secret=registry_secret,
            enable_light_sleep=_experimental_enable_light_sleep,
            deep_sleep_value=_experimental_deep_sleep_value,
            delete_after_delay=delete_after_delay,
            delete_after_inactivity_delay=delete_after_inactivity_delay,
            enable_mesh=enable_mesh,
            mesh_scope=mesh_scope,
            entrypoint=entrypoint,
            command=command,
            args=args,
            block_network=block_network,
            outbound_allowlist=outbound_allowlist,
            snapshot_id=snapshot_id,
            snapshot_type=snapshot_type,
            service_account_id=service_account_id,
        )
        sandbox_secret = spec.apply_sandbox_secret(sandbox_secret)

        from koyeb.api_async.exceptions import ApiException as AsyncApiException

        cp = AsyncControlPlane(get_async_api_clients(api_token, host))

        # Use provided app_id or create a new app
        created_app = False
        if app_id is None:
            app_id = await cp.create_app(spec.app_payload())
            created_app = True

        async def _delete_created_app() -> bool:
            """Delete the app this call created; never masks the real error.
            Shielded so a cancelled create still cleans up. Returns whether
            the app is gone."""
            if not created_app:
                return True
            try:
                await asyncio.shield(cp.delete_app(app_id))
                return True
            except BaseException as cleanup_error:
                logger.warning(
                    f"Failed to delete app {app_id} after sandbox creation error: {cleanup_error}"
                )
                return False

        deadline = time.monotonic() + timeout
        sidecar_infos: List[SidecarInfo] = []
        if sidecars:
            try:
                sidecar_infos = await _create_sidecars_async(cp, sidecars, app_id, spec)
                if wait_ready:
                    await _wait_sidecars_async(
                        cp, sidecar_infos, timeout, poll_interval
                    )
            except BaseException as e:
                # A sidecar that ran and failed may be worth inspecting;
                # anything else (including cancellation) cleans up.
                keep = isinstance(e, SidecarError) and not cleanup_on_failure
                deleted = None if keep else await _delete_created_app()
                _with_outcome(e, _app_outcome(deleted, app_id))
                raise

        try:
            service_id = await cp.create_service(spec.create_service_payload(app_id))
        except AsyncApiException as e:
            deleted = await _delete_created_app()
            error = SandboxError(f"Failed to create sandbox '{name}': {e}")
            if sidecars:
                _with_outcome(error, _app_outcome(deleted, app_id))
            raise error from e
        except BaseException as e:
            deleted = await _delete_created_app()
            if sidecars:
                _with_outcome(e, _app_outcome(deleted, app_id))
            raise

        sandbox = cls(
            sandbox_id=name,
            app_id=app_id,
            service_id=service_id,
            name=name,
            api_token=api_token,
            sandbox_secret=sandbox_secret,
            poll_interval=poll_interval,
            host=host,
            snapshot_id=spec.snapshot_id,
        )
        sandbox._owns_app = created_app
        sandbox._sidecars = sidecar_infos
        if sidecar_infos and spec.delete_after_delay:
            await sandbox._align_sidecars_after_create(spec.delete_after_delay)
        if wait_ready:
            try:
                is_ready = await sandbox.wait_ready(
                    timeout=_remaining(deadline) if sidecars else timeout
                )
            except SandboxError as e:
                if cleanup_on_failure:
                    deleted = await _cleanup_after_failure_async(sandbox)
                    outcome = (
                        "The sandbox was deleted."
                        if deleted
                        else "The sandbox could not be deleted and may still exist."
                    )
                    e.args = (f"{e} {outcome}",)
                raise
            if not is_ready:
                if cleanup_on_failure:
                    deleted = await _cleanup_after_failure_async(sandbox)
                    outcome = (
                        "and was deleted"
                        if deleted
                        else "but could not be deleted and may still exist"
                    )
                    raise SandboxTimeoutError(
                        f"Sandbox '{sandbox.name}' did not become ready within {timeout} seconds "
                        f"{outcome}. Create with cleanup_on_failure=False to keep a "
                        f"timed-out sandbox for inspection."
                    )
                raise SandboxTimeoutError(
                    f"Sandbox '{sandbox.name}' did not become ready within {timeout} seconds. "
                    f"The sandbox was created but may not be ready yet. "
                    f"You can check its status with sandbox.is_healthy() or call sandbox.wait_ready() again."
                )

        return sandbox

    @classmethod
    async def list(
        cls,
        app_id: Optional[str] = None,
        name: Optional[str] = None,
        api_token: Optional[str] = None,
        host: Optional[str] = None,
    ) -> List["AsyncSandbox"]:
        """
        List sandbox services (async twin of :meth:`Sandbox.list`).

        Returns lazily-connected handles without executor secrets; use
        ``AsyncSandbox.get_from_id(handle.id)`` for a connected handle.
        """
        cp = AsyncControlPlane(get_async_api_clients(api_token, host))
        sandboxes: List["AsyncSandbox"] = []
        limit = 100
        offset = 0
        while True:
            services, count = await cp.list_services(
                offset=offset, limit=limit, name=name, app_id=app_id
            )
            for service in services:
                sandboxes.append(
                    cls(
                        sandbox_id=service.id,
                        app_id=service.app_id,
                        service_id=service.id,
                        name=service.name,
                        api_token=api_token,
                        host=host,
                    )
                )
            offset += limit
            if offset >= count:
                break
        return sandboxes

    async def _async_is_deployment_healthy(self) -> bool:
        """Check deployment health via async API."""
        try:
            cp = AsyncControlPlane(get_async_api_clients(self.api_token, self.host))
            deployment_id = self._deployment_id
            if not deployment_id:
                service = await cp.get_service(self.service_id)
                deployment_id = (
                    service.active_deployment_id or service.latest_deployment_id
                )
                if deployment_id:
                    self._deployment_id = deployment_id
                else:
                    return False

            deployment = await cp.get_deployment(deployment_id)
            return self._deployment_health(deployment)
        except SandboxDeploymentError:
            raise
        except Exception as e:
            logger.debug(f"Could not get deployment for service {self.service_id}: {e}")
            return False

    async def _async_check_executor_health(self) -> bool:
        """Check executor health via async client."""
        try:
            client = self._get_async_client()
            health_response = await client.health()
            if isinstance(health_response, dict):
                status = health_response.get("status", "").lower()
                return status in ["ok", "healthy", "ready"]
            return True
        except Exception:
            return False

    async def wait_ready(
        self,
        timeout: int = DEFAULT_INSTANCE_WAIT_TIMEOUT,
        poll_interval: Optional[float] = None,
    ) -> bool:
        """
        Wait for sandbox to become ready with exponential backoff async polling.

        First waits for the deployment status to become HEALTHY, then polls the
        sandbox health endpoint to confirm the executor is responsive.

        Polls every 0.1s for the first 10s, then doubles the interval each
        time up to poll_interval.

        Args:
            timeout: Maximum time to wait in seconds
            poll_interval: Maximum time between health checks in seconds (defaults to instance poll_interval)

        Returns:
            bool: True if sandbox became ready, False if timeout
        """
        if poll_interval is None:
            poll_interval = self.poll_interval
        start_time = time.time()
        deployment_healthy = False
        current_interval = min(FAST_POLL_INTERVAL, poll_interval)

        while time.time() - start_time < timeout:
            if not deployment_healthy:
                deployment_healthy = await self._async_is_deployment_healthy()
                if not deployment_healthy:
                    await asyncio.sleep(current_interval)
                    current_interval = _next_poll_interval(
                        time.time() - start_time, current_interval, poll_interval
                    )
                    continue

            is_healthy = await self._async_check_executor_health()
            if is_healthy:
                return True

            await asyncio.sleep(current_interval)
            current_interval = _next_poll_interval(
                time.time() - start_time, current_interval, poll_interval
            )

        return False

    async def wait_tcp_proxy_ready(
        self,
        timeout: int = DEFAULT_INSTANCE_WAIT_TIMEOUT,
        poll_interval: Optional[float] = None,
    ) -> bool:
        """
        Wait for TCP proxy to become ready and available asynchronously.

        Polls the deployment metadata with exponential backoff until the TCP proxy
        information is available. Starts at 0.1s intervals, doubling up to poll_interval.

        Args:
            timeout: Maximum time to wait in seconds
            poll_interval: Maximum time between checks in seconds (defaults to instance poll_interval)

        Returns:
            bool: True if TCP proxy became ready, False if timeout
        """
        if poll_interval is None:
            poll_interval = self.poll_interval
        start_time = time.time()
        current_interval = 0.1

        cp = AsyncControlPlane(get_async_api_clients(self.api_token, self.host))

        while time.time() - start_time < timeout:
            try:
                service = await cp.get_service(self.service_id)
                if service.active_deployment_id:
                    deployment = await cp.get_deployment(service.active_deployment_id)
                    if self._tcp_proxy_ready(deployment):
                        return True
            except Exception:
                pass

            await asyncio.sleep(current_interval)
            current_interval = min(current_interval * 2, poll_interval)

        return False

    async def delete(self) -> None:
        """Delete the sandbox instance asynchronously.

        Deletes the whole app for SDK-created sandboxes; only the service
        when the sandbox lives in a caller-provided app.
        """
        cp = AsyncControlPlane(get_async_api_clients(self.api_token, self.host))
        if self._owns_app:
            await cp.delete_app(self.app_id)
        else:
            # Caller-provided app: deleting it would destroy unrelated services.
            await cp.delete_service(self.service_id)

    async def snapshot(
        self,
        name: str,
        snapshot_type: Optional["SnapshotType"] = None,
        wait_available: bool = True,
        timeout: int = 600,
    ) -> "Snapshot":
        """
        Create a snapshot of this sandbox asynchronously.

        Captures the current state of the sandbox's filesystem (and optionally
        running processes for FULL type) so it can be restored later.

        Args:
            name: Name for the snapshot
            snapshot_type: Type of snapshot to create (FILESYSTEM or FULL).
                Defaults to FILESYSTEM.
            wait_available: Whether to wait for snapshot to become available
            timeout: Timeout in seconds for waiting

        Returns:
            Snapshot: The created snapshot object

        Raises:
            SandboxError: If snapshot creation fails
        """
        from .snapshot import Snapshot, SnapshotType

        if snapshot_type is None:
            snapshot_type = SnapshotType.FILESYSTEM

        try:
            from koyeb.api_async.models.instance_snapshot_type import (
                InstanceSnapshotType,
            )
            from koyeb.api_async.models.create_instance_snapshot_request import (
                CreateInstanceSnapshotRequest,
            )
            from .clients import get_async_api_clients
            from .snapshot import SnapshotStatus

            # Get async API clients
            clients = get_async_api_clients(self.api_token, self.host)

            from koyeb.api.models.instance_status import InstanceStatus

            # Get the first running instance for this service
            instances_reply = await clients.instances.list_instances(
                service_id=self.service_id,
                statuses=[
                    InstanceStatus.HEALTHY,
                    InstanceStatus.STARTING,
                    InstanceStatus.ALLOCATING,
                ],
                limit="1",
            )

            if not instances_reply.instances or len(instances_reply.instances) == 0:
                raise SandboxError(
                    f"No running instances found for service {self.service_id}"
                )

            instance = instances_reply.instances[0]
            instance_id = instance.id

            # Map SnapshotType to InstanceSnapshotType
            if snapshot_type == SnapshotType.FILESYSTEM:
                instance_snapshot_type = (
                    InstanceSnapshotType.INSTANCE_SNAPSHOT_TYPE_FILESYSTEM
                )
            else:
                instance_snapshot_type = (
                    InstanceSnapshotType.INSTANCE_SNAPSHOT_TYPE_FULL
                )

            # Create the snapshot via API
            create_request = CreateInstanceSnapshotRequest(
                instance_id=instance_id,
                name=name,
                type=instance_snapshot_type,
            )

            reply = await clients.instance_snapshots.create_instance_snapshot(
                create_request
            )

            if not reply.instance_snapshot:
                raise SandboxError(
                    "Failed to create snapshot: no snapshot returned from API"
                )

            api_snapshot = reply.instance_snapshot

            # Convert API snapshot to our Snapshot object
            # Include the sandbox_secret so spawned sandboxes can use the same executor
            snapshot = Snapshot._from_instance_api_snapshot(
                api_snapshot,
                self.api_token,
                self.host,
                sandbox_secret=self.sandbox_secret,
            )

            # Wait for snapshot to become available if requested
            if wait_available:
                start_time = time.time()
                while time.time() - start_time < timeout:
                    snapshot.refresh()
                    if snapshot.status == SnapshotStatus.AVAILABLE:
                        break
                    if snapshot.status == SnapshotStatus.FAILED:
                        raise SandboxError(
                            f"Snapshot creation failed: {snapshot.messages}"
                        )
                    await asyncio.sleep(self.poll_interval)
                else:
                    raise SandboxTimeoutError(
                        f"Snapshot did not become available within {timeout} seconds"
                    )

            return snapshot

        except Exception as e:
            raise SandboxError(f"Failed to create snapshot: {e}") from e

    @classmethod
    async def create_from_snapshot(
        cls,
        snapshot: Union["Snapshot", str],
        name: Optional[str] = None,
        wait_ready: bool = True,
        timeout: int = 300,
        **create_kwargs,
    ) -> "AsyncSandbox":
        """
        Create a new async sandbox from a snapshot.

        Args:
            snapshot: Snapshot object or snapshot ID string
            name: Name for the new sandbox
            wait_ready: Whether to wait for sandbox to be ready
            timeout: Timeout in seconds
            **create_kwargs: Additional arguments to pass to create()

        Returns:
            AsyncSandbox: A new async sandbox instance
        """
        create_params = {
            "snapshot": snapshot,
            "wait_ready": wait_ready,
            "timeout": timeout,
        }
        if name:
            create_params["name"] = name

        create_params.update(create_kwargs)
        return await cls.create(**create_params)

    async def is_healthy(self) -> bool:
        """Check if sandbox is healthy and ready for operations asynchronously.

        Raises SandboxDeploymentError when the deployment reached a terminal
        state (e.g. STOPPED) — classification fails closed.
        """
        if not await self._async_is_deployment_healthy():
            return False
        return await self._async_check_executor_health()

    @property
    def exec(self) -> "AsyncSandboxExecutor":
        """Get async command execution interface"""
        if self._executor is None:
            from .exec import AsyncSandboxExecutor

            self._executor = AsyncSandboxExecutor(self)
        return self._executor

    @property
    def filesystem(self) -> "AsyncSandboxFilesystem":
        """Get filesystem operations interface"""
        if self._filesystem is None:
            from .filesystem import AsyncSandboxFilesystem

            self._filesystem = AsyncSandboxFilesystem(self)
        return self._filesystem

    async def expose_port(self, port: int) -> ExposedPort:
        """Expose a port to external connections via TCP proxy asynchronously."""
        validate_port(port)
        client = self._get_async_client()
        try:
            try:
                await client.unbind_port()
            except Exception as e:
                logger.debug(f"Error unbinding existing port (this is okay): {e}")

            response = await client.bind_port(port)
            self._check_response_error(response, f"expose port {port}")

            url = self._get_url()
            if not url:
                raise SandboxError("URL not available for exposed port")

            exposed_port = int(response.get("port", port))
            return ExposedPort(port=exposed_port, exposed_at=url)
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to expose port {port}: {str(e)}") from e

    async def unexpose_port(self) -> None:
        """Unexpose a port from external connections asynchronously."""
        client = self._get_async_client()
        try:
            response = await client.unbind_port()
            self._check_response_error(response, "unexpose port")
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to unexpose port: {str(e)}") from e

    async def launch_process(
        self, cmd: str, cwd: Optional[str] = None, env: Optional[Dict[str, str]] = None
    ) -> str:
        """Launch a background process in the sandbox asynchronously."""
        client = self._get_async_client()
        try:
            response = await client.start_process(cmd, cwd, env)
            process_id = response.get("id")
            if process_id:
                return process_id
            error_msg = response.get("error", response.get("message", "Unknown error"))
            raise SandboxError(f"Failed to launch process: {error_msg}")
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to launch process: {str(e)}") from e

    async def kill_process(self, process_id: str) -> None:
        """Kill a background process by its ID asynchronously."""
        client = self._get_async_client()
        try:
            response = await client.kill_process(process_id)
            self._check_response_error(response, f"kill process {process_id}")
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to kill process {process_id}: {str(e)}") from e

    async def list_processes(self) -> List[ProcessInfo]:
        """List all background processes asynchronously."""
        client = self._get_async_client()
        try:
            response = await client.list_processes()
            processes_data = response.get("processes", [])
            return [ProcessInfo(**process) for process in processes_data]
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to list processes: {str(e)}") from e

    async def kill_all_processes(self) -> int:
        """Kill all running background processes asynchronously."""
        processes = await self.list_processes()
        killed_count = 0
        for process in processes:
            process_id = process.id
            status = process.status
            # Only kill running processes
            if process_id and status == "running":
                try:
                    await self.kill_process(process_id)
                    killed_count += 1
                except SandboxError:
                    # Continue killing other processes even if one fails
                    pass
        return killed_count

    async def update_lifecycle(
        self,
        delete_after_delay: Optional[int] = None,
        delete_after_inactivity: Optional[int] = None,
    ) -> None:
        """Update the sandbox's life cycle settings asynchronously.

        See Sandbox.update_lifecycle, including the sidecar rules.
        """
        if self._sidecars and delete_after_inactivity:
            raise SidecarError(INACTIVITY_WITH_SIDECARS)
        try:
            from .clients import get_async_api_clients
            from koyeb.api_async.models.create_service import (
                ServiceLifeCycle as AsyncServiceLifeCycle,
            )
            from koyeb.api_async.models.update_service import (
                UpdateService as AsyncUpdateService,
            )

            clients = get_async_api_clients(self.api_token, self.host)
            service_response = await clients.services.get_service(self.service_id)
            service = service_response.service

            if not service:
                raise SandboxError("Sandbox service not found")

            deployment_response = await clients.deployments.get_deployment(
                service.latest_deployment_id
            )
            deployment = deployment_response.deployment

            sidecars = await self._lifecycle_sidecars_async(clients, deployment)
            if sidecars and delete_after_inactivity:
                raise SidecarError(INACTIVITY_WITH_SIDECARS)
            if sidecars and delete_after_delay is not None:
                await self._update_sidecars_delete_after(
                    clients, sidecars, delete_after_delay, service.created_at
                )

            life_cycle = service.life_cycle or AsyncServiceLifeCycle()
            if delete_after_delay is not None:
                life_cycle.delete_after_create = delete_after_delay
            if delete_after_inactivity is not None:
                life_cycle.delete_after_sleep = delete_after_inactivity

            # Pin the replacement deployment: the update redeploys, and
            # wait_ready() must poll the new deployment. The lifecycle is
            # already applied, so a failed id lookup must not surface as an
            # update failure.
            reply = await clients.services.update_service(
                id=self.service_id,
                service=AsyncUpdateService(
                    definition=deployment.definition,
                    life_cycle=life_cycle,
                ),
            )
            new_deployment_id = (
                reply.service.latest_deployment_id
                if reply is not None and reply.service is not None
                else None
            )
            if not new_deployment_id:
                try:
                    new_deployment_id = (
                        await clients.services.get_service(id=self.service_id)
                    ).service.latest_deployment_id
                except Exception as e:
                    logger.debug(
                        f"Could not resolve new deployment id for service {self.service_id}: {e}"
                    )
            if self._async_client is not None:
                try:
                    await self._async_client.close()
                except Exception:
                    pass
                self._async_client = None
            self._reset_connection_state(new_deployment_id)
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to update life cycle: {str(e)}") from e

    async def _align_sidecars_after_create(self, delay: int) -> None:
        """Async twin of Sandbox._align_sidecars_after_create."""
        try:
            clients = get_async_api_clients(self.api_token, self.host)
            created = (
                await AsyncControlPlane(clients).get_service(self.service_id)
            ).created_at
            await self._update_sidecars_delete_after(
                clients, self._sidecars, delay, created
            )
        except Exception as e:
            logger.warning(f"Could not align sidecar expiry with the sandbox: {e}")

    async def _lifecycle_sidecars_async(
        self, clients: Any, deployment: Any
    ) -> List[SidecarInfo]:
        """Async twin of Sandbox._lifecycle_sidecars."""
        env = {e.key: e.value for e in (deployment.definition.env or [])}
        if not env.get(SIDECARS_ENV):
            return list(self._sidecars)
        cp = AsyncControlPlane(clients)
        info = await cp.get_service(self.service_id)
        sidecars = await _find_sidecars_async(cp, info, env)
        self._sidecars = sidecars
        return sidecars

    async def _update_sidecars_delete_after(
        self,
        clients: Any,
        sidecars: List[SidecarInfo],
        delay: int,
        sandbox_created_at: Any,
    ) -> None:
        """Async twin of Sandbox._update_sidecars_delete_after."""
        from koyeb.api_async.models.create_service import (
            ServiceLifeCycle as AsyncServiceLifeCycle,
        )
        from koyeb.api_async.models.update_service import (
            UpdateService as AsyncUpdateService,
        )

        cp = AsyncControlPlane(clients)
        failed = []
        for info in sidecars:
            try:
                current = await cp.get_service(info.service_id)
                target = aligned_delete_after(
                    delay, sandbox_created_at, current.created_at
                )
                if (current.delete_after_create or 0) == target:
                    continue
                await clients.services.update_service(
                    id=info.service_id,
                    service=AsyncUpdateService(
                        life_cycle=AsyncServiceLifeCycle(delete_after_create=target)
                    ),
                    update_mask="life_cycle.delete_after_create",
                )
            except Exception as e:
                logger.debug(f"Sidecar '{info.name}' life cycle update failed: {e}")
                failed.append(info.name)
        if failed:
            raise SidecarError(
                "Nothing was changed on the sandbox: the life cycle of sidecar "
                + ", ".join(f"'{n}'" for n in failed)
                + " could not be updated. Retry update_lifecycle."
            )

    async def update_network_policy(
        self,
        block_network: bool = False,
        outbound_allowlist: Optional[List[str]] = None,
    ) -> None:
        """Update the sandbox's network policy asynchronously.

        Warning: applying a new network policy triggers a redeployment of the
        sandbox service. The sandbox is restarted and any in-memory or
        non-persisted state is lost. This method does not wait for the
        redeployment to finish; it repoints the sandbox at the new deployment
        and clears cached connection state, so call wait_ready() afterwards to
        block until the replacement deployment is healthy before issuing further
        operations.

        See Sandbox.update_network_policy for full documentation.

        Raises:
            EgressPolicyError: If both block_network and outbound_allowlist are
                passed, or an allowlist entry is not a valid IP address or CIDR
            SandboxError: If updating the network policy fails
        """
        if self._sidecars and (block_network or outbound_allowlist is not None):
            raise SidecarError(EGRESS_WITH_SIDECARS)
        network_policy = build_network_policy(block_network, outbound_allowlist)
        if network_policy is None:
            network_policy = NetworkPolicy(
                egress=EgressPolicy(mode=EgressPolicyMode.EGRESS_POLICY_MODE_DEFAULT)
            )

        try:
            cp = AsyncControlPlane(get_async_api_clients(self.api_token, self.host))
            service = await cp.get_service(self.service_id)
            definition = await cp.deployment_definition(service.latest_deployment_id)
            if (block_network or outbound_allowlist is not None) and _lists_sidecars(
                definition
            ):
                raise SidecarError(EGRESS_WITH_SIDECARS)
            definition["network_policy"] = _keep_mesh(
                network_policy.to_dict(), definition.get("network_policy")
            )

            # Pin the sandbox to the new deployment so wait_ready() polls
            # the replacement; a failed id lookup must not surface as an
            # update failure.
            new_deployment_id = await cp.update_service(self.service_id, definition)
            if not new_deployment_id:
                try:
                    new_deployment_id = (
                        await cp.get_service(self.service_id)
                    ).latest_deployment_id
                except Exception as e:
                    logger.debug(
                        f"Could not resolve new deployment id for service {self.service_id}: {e}"
                    )
            if self._async_client is not None:
                try:
                    await self._async_client.close()
                except Exception:
                    pass
                self._async_client = None
            self._reset_connection_state(new_deployment_id)
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            raise SandboxError(f"Failed to update network policy: {str(e)}") from e

    async def __aenter__(self) -> "AsyncSandbox":
        """Async context manager entry - returns self."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit - automatically deletes the sandbox."""
        try:
            # Clean up clients if they exist
            if self._async_client is not None:
                await self._async_client.close()
            if self._client is not None:
                self._client.close()
            await self.delete()
        except Exception as e:
            logger.warning(f"Error during sandbox cleanup: {e}")
