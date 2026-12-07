from __future__ import annotations

import asyncio
from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class GraphifyConnectionError(Exception):
    pass


class GraphifyClient:
    """
    Cliente MCP persistente.

    La conexión se abre desde el lifespan del servidor y se cierra
    desde ese mismo contexto. Las peticiones solo utilizan la sesión
    existente: no crean ni destruyen contextos AnyIO.
    """

    def __init__(
        self,
        command: str,
        args: list[str],
        call_timeout_seconds: float = 60,
        connect_timeout_seconds: float = 30,
        max_reconnect_attempts: int = 3,
        reconnect_backoff_seconds: float = 2,
    ):
        self.command = command
        self.args = args
        self.call_timeout = call_timeout_seconds
        self.connect_timeout = connect_timeout_seconds

        # Se conservan por compatibilidad con config.yml.
        # La reconexión automática queda desactivada en esta versión.
        self.max_reconnect = max_reconnect_attempts
        self.backoff = reconnect_backoff_seconds

        self.session: ClientSession | None = None
        self.stack: AsyncExitStack | None = None
        self.lock = asyncio.Lock()

    async def connect(self) -> None:
        if self.session is not None:
            return

        stack = AsyncExitStack()

        env = {
            "PATH": "/usr/bin:/bin",
            "HOME": "/tmp",
            "PYTHONDONTWRITEBYTECODE": "1",
        }

        try:
            params = StdioServerParameters(
                command=self.command,
                args=self.args,
                env=env,
            )

            read_stream, write_stream = await stack.enter_async_context(
                stdio_client(params)
            )

            session = await stack.enter_async_context(
                ClientSession(read_stream, write_stream)
            )

            await asyncio.wait_for(
                session.initialize(),
                timeout=self.connect_timeout,
            )

            # Guardamos los contextos únicamente después de inicializar.
            self.stack = stack
            self.session = session

        except BaseException:
            # La limpieza ocurre en el mismo contexto que abrió la conexión.
            await stack.aclose()
            raise

    async def close(self) -> None:
        async with self.lock:
            stack = self.stack
            self.stack = None
            self.session = None

            if stack is not None:
                await stack.aclose()

    def _require_session(self) -> ClientSession:
        if self.session is None:
            raise GraphifyConnectionError(
                "Graphify no está conectado. Reinicia el puente MCP."
            )
        return self.session

    async def list_tools(self) -> list[Any]:
        async with self.lock:
            session = self._require_session()

            try:
                result = await asyncio.wait_for(
                    session.list_tools(),
                    timeout=self.call_timeout,
                )
                return result.tools
            except Exception:
                # No cerramos aquí: el lifespan es propietario del contexto.
                raise

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any],
    ) -> Any:
        async with self.lock:
            session = self._require_session()

            try:
                # No repetimos llamadas fallidas: evitamos duplicados.
                return await asyncio.wait_for(
                    session.call_tool(name, arguments),
                    timeout=self.call_timeout,
                )
            except Exception:
                # La conexión se cerrará desde el lifespan al apagar el puente.
                raise
