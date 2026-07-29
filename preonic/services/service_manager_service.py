"""Service management service — start, stop, restart, and inspect system services."""

from __future__ import annotations

import platform
import subprocess
from typing import Any

from preonic.exceptions import CommandError, PlatformError

__all__ = [
    "ServiceManagerService",
]


class ServiceManagerService:
    """Manage system services across Linux, macOS, and Windows."""

    _TIMEOUT: int = 30

    @staticmethod
    def _platform() -> str:
        system = platform.system().lower()
        if system == "linux":
            return "linux"
        if system == "darwin":
            return "macos"
        if system == "windows":
            return "windows"
        return "unsupported"

    @staticmethod
    def _run(cmd: list[str], *, check: bool = False) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=ServiceManagerService._TIMEOUT,
                check=check,
            )
        except FileNotFoundError as exc:
            raise CommandError(f"Command not found: {cmd[0]!r}. Is it installed?") from exc
        except subprocess.TimeoutExpired as exc:
            raise CommandError(
                f"Command timed out after {ServiceManagerService._TIMEOUT}s: {' '.join(cmd)}"
            ) from exc
        except PermissionError as exc:
            raise CommandError(
                f"Permission denied. Try running with sudo: {' '.join(cmd)}"
            ) from exc

    @classmethod
    def list_services(cls) -> list[dict[str, Any]]:
        """Return a list of system services with name, status, enabled, and description."""
        plat = cls._platform()

        if plat == "unsupported":
            raise PlatformError(
                f"Unsupported platform: {platform.system()}. "
                "Service management is only supported on Linux, macOS, and Windows."
            )

        if plat == "linux":
            return cls._list_systemd()
        if plat == "macos":
            return cls._list_launchd()
        return cls._list_sc()

    @classmethod
    def get_status(cls, service: str) -> dict[str, Any]:
        """Return status details for a single service."""
        plat = cls._platform()

        if plat == "unsupported":
            raise PlatformError(
                f"Unsupported platform: {platform.system()}. "
                "Service management is only supported on Linux, macOS, and Windows."
            )

        if plat == "linux":
            return cls._status_systemd(service)
        if plat == "macos":
            return cls._status_launchd(service)
        return cls._status_sc(service)

    @classmethod
    def start_service(cls, service: str) -> dict[str, Any]:
        """Start a service and return the result."""
        plat = cls._platform()

        if plat == "unsupported":
            raise PlatformError(
                f"Unsupported platform: {platform.system()}. "
                "Service management is only supported on Linux, macOS, and Windows."
            )

        if plat == "linux":
            return cls._control_systemd(service, "start")
        if plat == "macos":
            return cls._control_launchd(service, "start")
        return cls._control_sc(service, "start")

    @classmethod
    def stop_service(cls, service: str) -> dict[str, Any]:
        """Stop a service and return the result."""
        plat = cls._platform()

        if plat == "unsupported":
            raise PlatformError(
                f"Unsupported platform: {platform.system()}. "
                "Service management is only supported on Linux, macOS, and Windows."
            )

        if plat == "linux":
            return cls._control_systemd(service, "stop")
        if plat == "macos":
            return cls._control_launchd(service, "stop")
        return cls._control_sc(service, "stop")

    @classmethod
    def restart_service(cls, service: str) -> dict[str, Any]:
        """Restart a service and return the result."""
        plat = cls._platform()

        if plat == "unsupported":
            raise PlatformError(
                f"Unsupported platform: {platform.system()}. "
                "Service management is only supported on Linux, macOS, and Windows."
            )

        if plat == "linux":
            return cls._control_systemd(service, "restart")
        if plat == "macos":
            return cls._control_launchd(service, "restart")
        return cls._control_sc(service, "restart")

    # ── Linux (systemctl) ─────────────────────────────────────────────

    @classmethod
    def _list_systemd(cls) -> list[dict[str, Any]]:
        result = cls._run(
            [
                "systemctl",
                "list-units",
                "--type=service",
                "--all",
                "--no-pager",
                "--plain",
                "--no-legend",
            ],
        )
        if result.returncode != 0:
            raise CommandError(
                f"systemctl list-units failed: {result.stderr.strip() or 'unknown error'}. "
                "Try running with sudo."
            )

        services: list[dict[str, Any]] = []
        for line in result.stdout.splitlines():
            parts = line.split(None, 4)
            if len(parts) < 4:
                continue
            name = parts[0].removesuffix(".service")
            active_state = parts[2]
            sub_state = parts[3]
            description = parts[4] if len(parts) > 4 else ""

            enabled = cls._systemd_is_enabled(name)

            services.append(
                {
                    "name": name,
                    "status": f"{active_state}/{sub_state}",
                    "enabled": enabled,
                    "description": description,
                }
            )

        return services

    @staticmethod
    def _systemd_is_enabled(name: str) -> bool:
        try:
            result = subprocess.run(
                ["systemctl", "is-enabled", name],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.stdout.strip() == "enabled"
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            return False

    @classmethod
    def _status_systemd(cls, service: str) -> dict[str, Any]:
        result = cls._run(["systemctl", "status", service, "--no-pager", "--no-legend"])

        if result.returncode != 0 and not result.stdout:
            error_msg = result.stderr.strip() or result.stdout.strip()
            if "not found" in error_msg.lower() or "could not be found" in error_msg.lower():
                raise CommandError(f"Service not found: {service}")
            raise CommandError(f"Failed to get status for {service}: {error_msg}")

        enabled = cls._systemd_is_enabled(service)
        active = "active" in result.stdout
        status_line = "active" if active else "inactive"

        for line in result.stdout.splitlines():
            if "Active:" in line:
                status_line = line.split("Active:", 1)[1].strip().split(";")[0].strip()
                break

        return {
            "name": service,
            "status": status_line,
            "enabled": enabled,
            "details": result.stdout.strip(),
        }

    @classmethod
    def _control_systemd(cls, service: str, action: str) -> dict[str, Any]:
        result = cls._run(["systemctl", action, service])

        if result.returncode != 0:
            error_msg = result.stderr.strip() or result.stdout.strip()
            if "not found" in error_msg.lower() or "could not be found" in error_msg.lower():
                raise CommandError(f"Service not found: {service}")
            if "permission denied" in error_msg.lower() or "access denied" in error_msg.lower():
                raise CommandError(
                    f"Permission denied to {action} service '{service}'. Try running with sudo."
                )
            raise CommandError(f"Failed to {action} service '{service}': {error_msg}")

        return {
            "name": service,
            "action": action,
            "success": True,
        }

    # ── macOS (launchctl) ─────────────────────────────────────────────

    @classmethod
    def _list_launchd(cls) -> list[dict[str, Any]]:
        result = cls._run(["launchctl", "list"])
        if result.returncode != 0:
            raise CommandError(f"launchctl list failed: {result.stderr.strip() or 'unknown error'}")

        services: list[dict[str, Any]] = []
        for line in result.stdout.splitlines()[1:]:
            parts = line.split(None, 2)
            if len(parts) < 2:
                continue
            pid = parts[0]
            exit_code = parts[1]
            name = parts[2] if len(parts) > 2 else ""

            if not name:
                continue

            status = "running" if pid != "-" else "stopped"

            services.append(
                {
                    "name": name,
                    "status": status,
                    "pid": pid if pid != "-" else None,
                    "exit_code": exit_code,
                }
            )

        return services

    @classmethod
    def _status_launchd(cls, service: str) -> dict[str, Any]:
        result = cls._run(["launchctl", "list", service])

        if result.returncode != 0:
            error_msg = result.stderr.strip()
            if (
                "could not find service" in error_msg.lower()
                or "unknown service" in error_msg.lower()
            ):
                raise CommandError(f"Service not found: {service}")
            raise CommandError(f"Failed to get status for {service}: {error_msg}")

        for line in result.stdout.splitlines():
            if line.startswith("PID"):
                parts = line.split("=")
                if len(parts) == 2:
                    pid = parts[1].strip()
                    return {
                        "name": service,
                        "status": "running",
                        "pid": pid,
                    }

        return {
            "name": service,
            "status": "stopped",
            "pid": None,
        }

    @classmethod
    def _control_launchd(cls, service: str, action: str) -> dict[str, Any]:
        # launchctl uses load/unload for start/stop, but start/stop work on
        # macOS 10.10+ with the bootstrap domain.
        subcommand = action
        if action == "start":
            subcommand = "start"
        elif action == "stop":
            subcommand = "stop"
        elif action == "restart":
            # launchctl has no native restart; stop then start
            cls._run(["launchctl", "stop", service])
            result = cls._run(["launchctl", "start", service])
            if result.returncode != 0 and result.stderr.strip():
                error_msg = result.stderr.strip()
                if "could not find service" in error_msg.lower():
                    raise CommandError(f"Service not found: {service}")
                raise CommandError(f"Failed to restart service '{service}': {error_msg}")
            return {
                "name": service,
                "action": "restart",
                "success": True,
            }

        result = cls._run(["launchctl", subcommand, service])

        if result.returncode != 0:
            error_msg = result.stderr.strip()
            if "could not find service" in error_msg.lower():
                raise CommandError(f"Service not found: {service}")
            if "permission denied" in error_msg.lower():
                raise CommandError(
                    f"Permission denied to {action} service '{service}'. Try running with sudo."
                )
            raise CommandError(f"Failed to {action} service '{service}': {error_msg}")

        return {
            "name": service,
            "action": action,
            "success": True,
        }

    # ── Windows (sc) ──────────────────────────────────────────────────

    @classmethod
    def _list_sc(cls) -> list[dict[str, Any]]:
        result = cls._run(["sc", "query", "type=service", "state=all"])
        if result.returncode != 0:
            raise CommandError(f"sc query failed: {result.stderr.strip() or 'unknown error'}")

        services: list[dict[str, Any]] = []
        current: dict[str, Any] = {}

        state_map = {
            "1": "stopped",
            "2": "start_pending",
            "3": "stop_pending",
            "4": "running",
            "5": "continue_pending",
            "6": "pause_pending",
            "7": "paused",
        }

        for line in result.stdout.splitlines():
            line = line.strip()
            if line.startswith("SERVICE_NAME:"):
                if current:
                    services.append(current)
                name = line.split(":", 1)[1].strip()
                current = {"name": name, "status": "unknown", "enabled": False}
            elif line.startswith("STATE"):
                state_num = line.split(":", 1)[1].strip().split()[0]
                current["status"] = state_map.get(state_num, f"unknown({state_num})")
            elif line.startswith("DISPLAY_NAME:"):
                current["description"] = line.split(":", 1)[1].strip()

        if current:
            services.append(current)

        return services

    @classmethod
    def _status_sc(cls, service: str) -> dict[str, Any]:
        result = cls._run(["sc", "query", service])

        if result.returncode != 0:
            error_msg = result.stderr.strip()
            if "1060" in error_msg or "does not exist" in error_msg.lower():
                raise CommandError(f"Service not found: {service}")
            raise CommandError(f"Failed to get status for {service}: {error_msg}")

        state_map = {
            "1": "stopped",
            "2": "start_pending",
            "3": "stop_pending",
            "4": "running",
            "5": "continue_pending",
            "6": "pause_pending",
            "7": "paused",
        }

        status = "unknown"
        description = ""

        for line in result.stdout.splitlines():
            line = line.strip()
            if line.startswith("STATE"):
                state_num = line.split(":", 1)[1].strip().split()[0]
                status = state_map.get(state_num, f"unknown({state_num})")
            elif line.startswith("DISPLAY_NAME:"):
                description = line.split(":", 1)[1].strip()

        return {
            "name": service,
            "status": status,
            "description": description,
        }

    @classmethod
    def _control_sc(cls, service: str, action: str) -> dict[str, Any]:
        sc_action_map = {
            "start": "start",
            "stop": "stop",
            "restart": "stop",
        }

        sc_cmd = sc_action_map.get(action, action)
        result = cls._run(["sc", sc_cmd, service])

        if result.returncode != 0:
            error_msg = result.stderr.strip() or result.stdout.strip()
            if "1060" in error_msg or "does not exist" in error_msg.lower():
                raise CommandError(f"Service not found: {service}")
            if "access denied" in error_msg.lower():
                raise CommandError(
                    f"Permission denied to {action} service '{service}'. "
                    "Try running as Administrator."
                )
            raise CommandError(f"Failed to {action} service '{service}': {error_msg}")

        if action == "restart":
            start_result = cls._run(["sc", "start", service])
            if start_result.returncode != 0:
                raise CommandError(
                    f"Service stopped but failed to restart: {start_result.stderr.strip()}"
                )

        return {
            "name": service,
            "action": action,
            "success": True,
        }
