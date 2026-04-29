"""
Kapitel 13 - Beispiel 04: MwSt-Aufschlüsseler als MCP-Tool

Klassischer Helfer: Brutto und Netto auseinanderrechnen. Funktioniert in
beide Richtungen, der Parameter 'art' sagt, was die Eingabe ist.

Voraussetzung:
    pip install mcp

Starten:
    python Beispiel_04_mwst_tool.py        # MCP-Server-Modus
    python Beispiel_04_mwst_tool.py demo   # Demo-Aufrufe
"""
from mcp.server.fastmcp import FastMCP
from typing import Literal


server = FastMCP("MwSt-Tool")


@server.tool()
def mwst_aufschluesseln(
    betrag: float,
    steuersatz_prozent: float = 19.0,
    art: Literal["brutto", "netto"] = "brutto",
) -> dict:
    """Schlüsselt einen Betrag in Netto-, Steuer- und Brutto-Anteil auf.

    Verwende dieses Tool für Mehrwertsteuer-Berechnungen, wenn
    aus einem Brutto-Betrag der Netto-Betrag herausgerechnet werden
    soll, oder umgekehrt.

    Args:
        betrag: Der bekannte Betrag in Euro.
        steuersatz_prozent: Mehrwertsteuersatz in Prozent.
            Default 19. In Deutschland sind 7 (ermäßigt) und
            19 (regulär) üblich.
        art: Ob 'betrag' brutto (inkl. MwSt) oder netto (ohne MwSt) ist.

    Returns:
        Dictionary mit netto, mwst_betrag, brutto, steuersatz und währung.
    """
    if betrag < 0:
        raise ValueError("betrag muss >= 0 sein.")
    if steuersatz_prozent < 0:
        raise ValueError("steuersatz_prozent muss >= 0 sein.")

    satz = steuersatz_prozent / 100

    if art == "brutto":
        brutto = betrag
        netto = brutto / (1 + satz)
    else:  # netto
        netto = betrag
        brutto = netto * (1 + satz)

    mwst = brutto - netto

    return {
        "netto": round(netto, 2),
        "mwst_betrag": round(mwst, 2),
        "brutto": round(brutto, 2),
        "steuersatz_prozent": steuersatz_prozent,
        "waehrung": "EUR",
    }


def demo() -> None:
    print("Demo: MwSt-Aufschlüsselung\n")

    print("1. Brutto 119 EUR (19% MwSt) -> Netto und Steueranteil:")
    print(f"   {mwst_aufschluesseln(119, 19, 'brutto')}")

    print("\n2. Netto 100 EUR -> Brutto mit 19% aufschlagen:")
    print(f"   {mwst_aufschluesseln(100, 19, 'netto')}")

    print("\n3. Lebensmittel: Brutto 10,70 EUR (7% MwSt):")
    print(f"   {mwst_aufschluesseln(10.70, 7, 'brutto')}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    else:
        server.run()
