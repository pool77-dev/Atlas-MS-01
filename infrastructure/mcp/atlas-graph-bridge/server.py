from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

from graphify_client import GraphifyClient
from policy import (
    ForbiddenArgument,
    Policy,
    PolicyConfig,
    ToolNotAllowed,
)


def load_config(path: Path) -> dict[str, Any]:
    # config.yml usa sintaxis JSON, que también es YAML válido.
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def make_policy(raw: dict[str, Any]) -> Policy:
    return Policy(
        PolicyConfig(
            project_path=raw["project_path"],
            allowed_tools=frozenset(raw["allowed_tools"]),
            denied_tools=frozenset(raw["denied_tools"]),
            forbidden_args=frozenset(raw["forbidden_args"]),
            audit_log_path=Path(raw["audit_log_path"]),
        )
    )


def public_tool(tool: Any) -> types.Tool:
    data = tool.model_dump(by_alias=True, exclude_none=True)
    schema = data.get("inputSchema", {})
    properties = schema.get("properties", {})

    forbidden = {
        "project_path",
        "project_root",
        "working_directory",
        "repo_path",
    }

    schema["properties"] = {
        key: value
        for key, value in properties.items()
        if key not in forbidden
    }

    schema["required"] = [
        key for key in schema.get("required", [])
        if key not in forbidden
    ]

    data["inputSchema"] = schema
    return types.Tool.model_validate(data)


def build_app(raw: dict[str, Any]) -> Server:
    policy = make_policy(raw)
    graph_config = raw["graphify"]

    client = GraphifyClient(
        command=graph_config["command"],
        args=graph_config.get("args", []),
        call_timeout_seconds=graph_config.get(
            "call_timeout_seconds", 60
        ),
        connect_timeout_seconds=graph_config.get(
            "connect_timeout_seconds", 30
        ),
        max_reconnect_attempts=graph_config.get(
            "max_reconnect_attempts", 3
        ),
        reconnect_backoff_seconds=graph_config.get(
            "reconnect_backoff_seconds", 2
        ),
    )

    @asynccontextmanager
    async def lifespan(server: Server):
        state = {"client": client, "policy": policy, "tools": {}}
        policy.audit("bridge_started", decision="info")

        try:
            # La conexión se abre aquí y se cierra aquí.
            # Así ambos contextos AnyIO pertenecen a la misma tarea.
            await client.connect()
            policy.audit("graphify_connected", decision="allow")
            yield state
        except Exception as exc:
            policy.audit(
                "graphify_lifecycle_error",
                decision="error",
                reason=type(exc).__name__,
            )
            raise
        finally:
            await client.close()
            policy.audit("bridge_stopped", decision="info")

    async def on_list_tools(ctx: Any, params: Any) -> types.ListToolsResult:
        state = ctx.lifespan_context
        active_policy: Policy = state["policy"]
        active_client: GraphifyClient = state["client"]

        try:
            upstream = await active_client.list_tools()
            visible = []

            for tool in upstream:
                if (
                    tool.name in active_policy.config.allowed_tools
                    and tool.name not in active_policy.config.denied_tools
                ):
                    visible.append(public_tool(tool))

            state["tools"] = {tool.name: tool for tool in visible}
            return types.ListToolsResult(tools=visible)

        except Exception as exc:
            active_policy.audit(
                "graphify_unavailable",
                decision="degraded",
                reason=type(exc).__name__,
            )
            # El bridge permanece vivo; una petición posterior puede
            # volver a intentar establecer la conexión.
            state["tools"] = {}
            return types.ListToolsResult(tools=[])

    async def on_call_tool(ctx: Any, params: Any) -> types.CallToolResult:
        state = ctx.lifespan_context
        active_policy: Policy = state["policy"]
        active_client: GraphifyClient = state["client"]

        name = params.name
        arguments = dict(params.arguments or {})

        try:
            active_policy.check_tool_allowed(name)
            clean_args = active_policy.validate_args(name, arguments)

            if name not in state["tools"]:
                raise ToolNotAllowed(
                    "La herramienta no está disponible en Graphify."
                )

        except (ToolNotAllowed, ForbiddenArgument) as exc:
            return types.CallToolResult(
                content=[
                    types.TextContent(type="text", text=f"RECHAZADO: {exc}")
                ],
                isError=True,
            )

        started = time.monotonic()

        try:
            result = await active_client.call_tool(name, clean_args)
            elapsed = int((time.monotonic() - started) * 1000)

            active_policy.audit_call(
                name,
                ok=not getattr(result, "is_error", False),
                duration_ms=elapsed,
                reason="upstream_result",
            )

            return result

        except Exception as exc:
            elapsed = int((time.monotonic() - started) * 1000)
            active_policy.audit_call(
                name,
                ok=False,
                duration_ms=elapsed,
                reason=type(exc).__name__,
            )

            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text="ERROR: Graphify no está disponible. "
                             "El fallo ha quedado registrado."
                    )
                ],
                isError=True,
            )

    return Server(
        "atlas-graph-bridge",
        version="1.0.0",
        on_list_tools=on_list_tools,
        on_call_tool=on_call_tool,
        lifespan=lifespan,
    )


async def main_async(config_path: Path) -> None:
    raw = load_config(config_path)

    if raw["graph_path"] != (
        "/home/atlas/atlas/graphify-out/graph.json"
    ):
        raise RuntimeError("La ruta del grafo no coincide con la ruta fija.")

    if not Path(raw["graph_path"]).is_file():
        raise RuntimeError("No existe el grafo fijo de Atlas.")

    app = build_app(raw)

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).with_name("config.yml"),
    )
    args = parser.parse_args()

    try:
        asyncio.run(main_async(args.config))
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        print(
            f"Atlas Graph Bridge: {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
