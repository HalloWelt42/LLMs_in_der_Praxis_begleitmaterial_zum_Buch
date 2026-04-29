"""
Kapitel 14 - Beispiel 02: Starke Tool-Beschreibung (Best Practice)

So wird's gemacht. Type-Hints für die Argumente, klar formuliertes
Wann/Wann-Nicht in der Docstring, Werte-Bereiche und Format-Angaben.

Vergleiche mit Beispiel_01_schwache_beschreibung.py.
"""
from mcp.server.fastmcp import FastMCP


server = FastMCP("Starkes-Beispiel")


@server.tool()
def waehrungsumrechnung(
    betrag: float,
    von: str,
    nach: str,
) -> dict:
    """Rechnet Geldbeträge zwischen zwei Währungen um.

    Verwende dieses Tool, wenn der Nutzer einen Betrag in einer
    anderen Währung wissen will (z.B. 'Wie viel sind 100 USD in
    Euro?'). Es nutzt aktuelle Wechselkurse von einer Live-API.

    Verwende dieses Tool NICHT für historische Wechselkurse oder
    für Krypto-Währungen.

    Args:
        betrag: Geldbetrag, der umgerechnet werden soll.
            Muss > 0 sein.
        von: ISO-4217-Code der Ausgangswährung (z.B. 'EUR', 'USD',
            'GBP', 'JPY'). Drei Großbuchstaben.
        nach: ISO-4217-Code der Zielwährung. Gleiche Regeln.

    Returns:
        Dictionary mit umgerechnet, kurs (1 von = X nach), zeitpunkt.
    """
    # Demo-Stub - in echt würdest du eine Wechselkurs-API anrufen.
    return {
        "umgerechnet": round(betrag * 0.92, 2),
        "kurs": 0.92,
        "zeitpunkt": "2026-04-29T10:00:00Z",
        "von": von,
        "nach": nach,
    }


def main() -> None:
    print("Best Practice: starke Tool-Beschreibung")
    print("=" * 60)
    print()
    print("Bestandteile einer guten Beschreibung:")
    print()
    print("  1. WAS tut das Tool? (erster Satz, knapp)")
    print('     "Rechnet Geldbeträge zwischen zwei Währungen um."')
    print()
    print("  2. WANN soll es verwendet werden? (mit Beispiel)")
    print('     "...wenn der Nutzer einen Betrag in einer anderen')
    print("       Währung wissen will (z.B. 'Wie viel sind 100 USD...')\"")
    print()
    print("  3. WANN NICHT? (negative Anweisungen sind Gold wert)")
    print('     "Verwende dieses Tool NICHT für historische Wechselkurse...\"')
    print()
    print("  4. ARGUMENTE: Typ, Bedeutung, Werte-Bereich")
    print('     "betrag: ... muss > 0 sein."')
    print('     "von: ISO-4217-Code (z.B. EUR, USD, GBP). Drei Großbuchstaben."')
    print()
    print("  5. RETURNS: was kommt zurück?")
    print('     "Dictionary mit umgerechnet, kurs, zeitpunkt."')


if __name__ == "__main__":
    main()
