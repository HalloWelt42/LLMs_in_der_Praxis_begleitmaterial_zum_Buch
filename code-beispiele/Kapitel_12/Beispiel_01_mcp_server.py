"""
Kapitel 12 - Beispiel 01: Einfacher MCP-Server mit FastMCP

FastMCP ist die High-Level-Schnittstelle des Python MCP-SDKs. Mit dem
@server.tool()-Dekorator wird aus einer normalen Python-Funktion ein
MCP-Tool. Der Tool-Name kommt aus dem Funktionsnamen, die Beschreibung
aus dem Docstring, das Schema aus den Type-Hints.

Voraussetzung:
    pip install mcp

Starten:
    python Beispiel_01_mcp_server.py
    (Der Server läuft dann auf Stdio und wartet auf MCP-Clients.)
"""
from mcp.server.fastmcp import FastMCP


# Server-Instanz mit Namen
server = FastMCP("Finanz-Tools")


@server.tool()
def zinseszins_berechnen(
    kapital: float,
    zinssatz_prozent: float,
    jahre: int,
) -> dict:
    """Berechnet das Endkapital nach Zinseszins.

    Args:
        kapital: Anfangskapital in Euro.
        zinssatz_prozent: Jährlicher Zinssatz in Prozent (z.B. 3.5).
        jahre: Laufzeit in vollen Jahren.

    Returns:
        Ein Dict mit Endkapital, Gesamtzinsen und Währung.
    """
    if kapital < 0 or jahre < 0:
        raise ValueError("Kapital und Jahre müssen positiv sein.")

    faktor = (1 + zinssatz_prozent / 100) ** jahre
    return {
        "endkapital": round(kapital * faktor, 2),
        "zinsen_gesamt": round(kapital * (faktor - 1), 2),
        "waehrung": "EUR",
    }


if __name__ == "__main__":
    # Startet den Server im Stdio-Modus.
    # Der MCP-Client kommuniziert über stdin/stdout mit diesem Prozess.
    server.run()
