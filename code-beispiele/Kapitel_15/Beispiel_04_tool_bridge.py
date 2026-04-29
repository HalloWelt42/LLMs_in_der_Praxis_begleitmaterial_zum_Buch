"""
Kapitel 15 - Beispiel 04: ToolBridge zwischen MCP und LLM

Klasse, die einen MCP-Server startet, dessen Tools auflistet und sie
in das von Anthropic erwartete Format konvertiert. Das ist die Brücke
zwischen Beispiel 13 (MCP-Server) und dem LLM-Loop in Beispiel 05.

Voraussetzung:
    pip install mcp anthropic
"""
import asyncio
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ToolBridge:
    """Verbindet einen MCP-Server mit dem LLM-Loop."""

    def __init__(self, server_script: str) -> None:
        self.server_params = StdioServerParameters(
            command="python",
            args=[server_script],
        )
        self.tools_metadaten: list[dict] = []
        self._session: ClientSession | None = None
        self._read = None
        self._write = None
        self._stack: AsyncExitStack | None = None

    async def starten(self) -> None:
        """Startet den MCP-Server-Subprozess und holt die Tool-Liste."""
        # AsyncExitStack hält die Stdio-Streams und die Session am Leben.
        # Beim aclose() werden beide sauber geschlossen.
        self._stack = AsyncExitStack()

        self._read, self._write = await self._stack.enter_async_context(
            stdio_client(self.server_params)
        )
        self._session = await self._stack.enter_async_context(
            ClientSession(self._read, self._write)
        )
        await self._session.initialize()

        # Tool-Liste vom Server holen und ins Anthropic-Format mappen
        antwort = await self._session.list_tools()
        for t in antwort.tools:
            self.tools_metadaten.append({
                "name": t.name,
                "description": t.description or "",
                "input_schema": t.inputSchema,
            })

    async def aufrufen(self, name: str, args: dict) -> str:
        """Ruft ein Tool auf und gibt das Ergebnis als String zurück."""
        if self._session is None:
            raise RuntimeError("ToolBridge wurde noch nicht gestartet.")

        ergebnis = await self._session.call_tool(name, args)

        # Inhalte können verschiedene Typen sein - hier nur Text
        teile = []
        for b in ergebnis.content:
            if hasattr(b, "text"):
                teile.append(b.text)
        return "\n".join(teile)

    async def beenden(self) -> None:
        """Räumt Subprozess und Streams sauber auf."""
        if self._stack:
            await self._stack.aclose()


async def demo() -> None:
    """Zeigt, wie die Bridge benutzt wird."""
    print("Demo: ToolBridge zu Beispiel_05_kompletter_server.py")
    print("(Stelle sicher, dass die Server-Datei aus Kapitel 13 da ist.)")
    print()

    bridge = ToolBridge(server_script="../Kapitel_13/Beispiel_05_kompletter_server.py")

    try:
        await bridge.starten()
        print("Server gestartet.")

        print(f"\nGefundene Tools ({len(bridge.tools_metadaten)}):")
        for t in bridge.tools_metadaten:
            print(f"  - {t['name']}")

        # Ein Tool aufrufen
        print("\nRufe zinseszins_berechnen auf...")
        ergebnis = await bridge.aufrufen(
            "zinseszins_berechnen",
            {"kapital": 5000, "zinssatz_prozent": 4, "jahre": 10},
        )
        print(f"Ergebnis: {ergebnis}")

    finally:
        await bridge.beenden()
        print("\nServer beendet.")


def main() -> None:
    asyncio.run(demo())


if __name__ == "__main__":
    main()
