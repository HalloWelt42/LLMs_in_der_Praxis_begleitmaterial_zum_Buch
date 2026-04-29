"""
Kapitel 14 - Beispiel 01: Schwache Tool-Beschreibung (Anti-Pattern)

Dieses Beispiel zeigt, wie man es NICHT macht. Eine vage Beschreibung
führt dazu, dass das Modell falsche Argumente liefert oder das Tool im
falschen Kontext aufruft.

Vergleiche mit Beispiel_02_starke_beschreibung.py.
"""
from mcp.server.fastmcp import FastMCP


server = FastMCP("Schwaches-Beispiel")


@server.tool()
def waehrungsumrechnung(betrag, von, nach):
    """Rechnet Währungen um."""
    # Stell dir vor, hier wäre echte Logik.
    return {"hinweis": "Demo-Stub, keine echte Berechnung."}


def main() -> None:
    print("Anti-Pattern: schwache Tool-Beschreibung")
    print("=" * 60)
    print()
    print("Probleme:")
    print("  - Keine Type-Hints  -> Modell weiss nicht, ob Zahl oder String.")
    print("  - 'Rechnet Währungen um.' ist als description zu vage:")
    print("    Wann genau soll das Tool aufgerufen werden?")
    print("    Welche Währungs-Codes werden unterstützt?")
    print("    Was wird zurückgegeben?")
    print()
    print("Was passieren wird:")
    print("  - Das Modell rät bei den Argumenten herum.")
    print("  - Manchmal wird 'EUR' und 'eur' und 'Euro' gemischt.")
    print("  - Bei Spezialfällen (Krypto, historische Kurse) ruft es")
    print("    das Tool trotzdem auf - obwohl das nicht funktioniert.")
    print()
    print("Lösung: Beispiel_02_starke_beschreibung.py")


if __name__ == "__main__":
    main()
