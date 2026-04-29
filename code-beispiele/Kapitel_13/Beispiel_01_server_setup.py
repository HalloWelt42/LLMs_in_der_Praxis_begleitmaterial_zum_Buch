"""
Kapitel 13 - Beispiel 01: Setup für den Finanz-Spezialisten-MCP-Server

Wir bauen einen MCP-Server, der mehrere Finanz-Tools bündelt.
pydantic nutzen wir für strukturierte Eingabe-Validierung,
typing.Literal für eingeschränkte Werte-Bereiche.

Diese Datei ist das Skelett. Die einzelnen Tools kommen in den
folgenden Beispielen dazu.

Voraussetzung:
    pip install mcp pydantic
"""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from typing import Literal


# Server-Instanz mit aussagekräftigem Namen
server = FastMCP("Finanz-Spezialisten")


# Beispiel für eine pydantic-Klasse, die wir später für Bilanzposten nutzen.
# pydantic validiert Inputs automatisch und liefert klare Fehlermeldungen,
# wenn das Modell falsch formatierte Daten liefert.
class Bilanzposten(BaseModel):
    """Ein einzelner Posten in der Bilanz."""
    bezeichnung: str = Field(..., description="Name des Postens, z.B. 'Maschinen'.")
    betrag: float = Field(..., description="Wert in Euro. Muss >= 0 sein.")


def main() -> None:
    print("Setup für den Finanz-Spezialisten-MCP-Server")
    print("=" * 60)
    print()
    print(f"Server-Name: {server.name}")
    print()
    print("Verwendete Bibliotheken:")
    print("  - mcp.server.fastmcp.FastMCP - Server-Framework")
    print("  - pydantic.BaseModel - Eingabe-Validierung")
    print("  - typing.Literal - eingeschränkte Werte")
    print()
    print("In den nächsten Beispielen kommen die eigentlichen Tools dazu:")
    print("  - Beispiel_02: Zinseszins-Rechner")
    print("  - Beispiel_03: Bilanz-Prüfer")
    print("  - Beispiel_04: MwSt-Aufschlüsseler")
    print("  - Beispiel_05: Kompletter Server (alles zusammen)")


if __name__ == "__main__":
    main()
