"""
Kapitel 12 - Beispiel 03: Programmatischer MCP-Client

Statt Claude Desktop benutzt du den MCP-Client direkt in Python. Praktisch,
wenn du einen MCP-Server in eine eigene Anwendung einbinden willst,
ohne über die Claude-Desktop-App gehen zu müssen.

Der Client startet den Server als Subprozess (Stdio-Transport) und
kommuniziert per JSON-RPC über die Standard-Streams.

Voraussetzung:
    pip install mcp
    Beispiel_01_mcp_server.py muss im selben Verzeichnis liegen
    (oder Pfad in StdioServerParameters anpassen).
"""
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Server-Verbindung definieren: welcher Befehl, welche Argumente
server_params = StdioServerParameters(
    command="python",
    args=["Beispiel_01_mcp_server.py"],
)


async def benutze_server() -> None:
    """Verbindet sich zum Server, listet Tools auf und ruft eines auf."""

    # stdio_client startet den Server-Prozess und gibt uns die Streams
    async with stdio_client(server_params) as (lesen, schreiben):

        # Eine Session über die Streams aufbauen
        async with ClientSession(lesen, schreiben) as session:
            await session.initialize()
            print("MCP-Session initialisiert.\n")

            # Liste aller verfügbaren Tools holen
            tools = await session.list_tools()
            print(f"Verfügbare Tools ({len(tools.tools)}):")
            for tool in tools.tools:
                # Beschreibung kürzen für die Anzeige
                beschreibung = (tool.description or "")[:60]
                print(f"  - {tool.name}: {beschreibung}")
            print()

            # Ein Tool aufrufen
            print("Rufe zinseszins_berechnen auf...")
            ergebnis = await session.call_tool(
                "zinseszins_berechnen",
                {
                    "kapital": 5000,
                    "zinssatz_prozent": 4,
                    "jahre": 10,
                },
            )

            print("Ergebnis:")
            for inhalt in ergebnis.content:
                # Tool-Ergebnisse können Text oder andere Typen sein
                if hasattr(inhalt, "text"):
                    print(f"  {inhalt.text}")


def main() -> None:
    asyncio.run(benutze_server())


if __name__ == "__main__":
    main()
