from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ToolNotAllowed(Exception):
    pass


class ForbiddenArgument(Exception):
    pass


@dataclass(frozen=True)
class PolicyConfig:
    project_path: str
    allowed_tools: frozenset[str]
    denied_tools: frozenset[str]
    forbidden_args: frozenset[str]
    audit_log_path: Path


class Policy:
    def __init__(self, config: PolicyConfig):
        self.config = config
        self.config.audit_log_path.parent.mkdir(
            parents=True, exist_ok=True
        )

    def audit(
        self,
        event: str,
        tool: str = "",
        decision: str = "",
        reason: str = "",
        duration_ms: int | None = None,
    ) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "component": "atlas-graph-bridge",
            "event": event,
            "tool": tool,
            "decision": decision,
            "reason": reason,
            "duration_ms": duration_ms,
        }

        path = self.config.audit_log_path
        fd = os.open(
            path,
            os.O_WRONLY | os.O_CREAT | os.O_APPEND,
            0o600,
        )
        with os.fdopen(fd, "a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")

    def check_tool_allowed(self, tool_name: str) -> None:
        if tool_name in self.config.denied_tools:
            self.audit(
                "tool_rejected", tool_name, "deny",
                "explicitly_denied"
            )
            raise ToolNotAllowed("Herramienta expresamente denegada.")

        if tool_name not in self.config.allowed_tools:
            self.audit(
                "tool_rejected", tool_name, "deny",
                "not_in_whitelist"
            )
            raise ToolNotAllowed("Herramienta fuera de la lista blanca.")

    def validate_args(
        self,
        tool_name: str,
        args: dict[str, Any],
    ) -> dict[str, Any]:
        if not isinstance(args, dict):
            self.audit(
                "arguments_rejected", tool_name, "deny",
                "arguments_not_object"
            )
            raise ForbiddenArgument("Los argumentos deben ser un objeto.")

        forbidden = self.config.forbidden_args.intersection(args.keys())

        if forbidden:
            # No guardar el valor recibido: puede contener rutas sensibles.
            names = ",".join(sorted(forbidden))
            self.audit(
                "arguments_rejected", tool_name, "deny",
                f"forbidden_arguments:{names}"
            )
            raise ForbiddenArgument(
                f"Argumentos no permitidos: {names}"
            )

        return dict(args)

    def audit_call(
        self,
        tool_name: str,
        ok: bool,
        duration_ms: int,
        reason: str = "",
    ) -> None:
        self.audit(
            "tool_call",
            tool_name,
            "allow" if ok else "error",
            reason,
            duration_ms,
        )
