"""
Kapitel 13 - Beispiel 02: Zinseszins-Rechner als MCP-Tool

Vollwertiger Spezialist mit:
  - unterjähriger Verzinsung (jährlich bis monatlich)
  - jährlichen Sonderzahlungen
  - effektivem Jahreszins
  - klaren Fehlermeldungen
  - strukturiertem Output mit Einheit

Das Wichtigste: die Docstring. Sie ist der einzige Hinweis für das Modell,
wann das Tool eingesetzt werden soll und wann nicht.

Voraussetzung:
    pip install mcp pydantic

Starten als MCP-Server:
    python Beispiel_02_zinseszins_tool.py
"""
from mcp.server.fastmcp import FastMCP
from typing import Literal


server = FastMCP("Zinseszins-Tool")


@server.tool()
def zinseszins_berechnen(
    kapital: float,
    zinssatz_prozent: float,
    jahre: int,
    zinsperiode: Literal["jaehrlich", "halbjaehrlich",
                         "vierteljaehrlich", "monatlich"] = "jaehrlich",
    jaehrliche_einzahlung: float = 0.0,
) -> dict:
    """Berechnet Zinseszins für ein Anfangskapital über mehrere Jahre.

    Verwende dieses Tool für alle Fragen zur Wertentwicklung von
    Geldanlagen mit fester Verzinsung. Es ist NICHT geeignet für
    Aktien (variable Renditen) oder Inflations-bereinigte Berechnungen.

    Args:
        kapital: Anfangskapital in Euro. Muss >= 0 sein.
        zinssatz_prozent: Jährlicher Nominalzinssatz in Prozent.
            Beispiel: 3.5 für 3,5%. Negative Werte für
            negative Verzinsung sind erlaubt.
        jahre: Laufzeit in vollen Jahren. Muss >= 0 und <= 100 sein.
        zinsperiode: Wie oft im Jahr werden Zinsen kapitalisiert.
            Default ist 'jaehrlich'. Bei monatlicher Verzinsung
            bekommst du für denselben Nominalzins ein leicht
            höheres Endkapital.
        jaehrliche_einzahlung: Zusätzliche Einzahlung pro Jahr,
            jeweils zu Beginn des Jahres. Default 0.

    Returns:
        Ein Dictionary mit endkapital, zinsen_gesamt, eingezahlt_gesamt,
        effektiver_jahreszins (die tatsächliche Jahresrendite bei
        unterjähriger Verzinsung) und währung.
    """
    # Validierung
    if kapital < 0:
        raise ValueError("kapital muss >= 0 sein.")
    if jahre < 0 or jahre > 100:
        raise ValueError("jahre muss zwischen 0 und 100 liegen.")

    # Zinsperioden pro Jahr
    perioden_pro_jahr = {
        "jaehrlich": 1,
        "halbjaehrlich": 2,
        "vierteljaehrlich": 4,
        "monatlich": 12,
    }[zinsperiode]

    # Berechnung
    zins_pro_periode = (zinssatz_prozent / 100) / perioden_pro_jahr
    aktuelles_kapital = kapital
    gesamt_eingezahlt = kapital

    for _ in range(jahre):
        # Jährliche Einzahlung am Anfang des Jahres
        if jaehrliche_einzahlung > 0:
            aktuelles_kapital += jaehrliche_einzahlung
            gesamt_eingezahlt += jaehrliche_einzahlung
        # Zinsen über die Perioden des Jahres
        for _ in range(perioden_pro_jahr):
            aktuelles_kapital *= (1 + zins_pro_periode)

    endkapital = round(aktuelles_kapital, 2)
    zinsen_gesamt = round(endkapital - gesamt_eingezahlt, 2)

    # Effektiver Jahreszins: bei monatlicher Verzinsung höher als nominal
    if perioden_pro_jahr > 1:
        effektiv = (1 + zins_pro_periode) ** perioden_pro_jahr - 1
        effektiv_prozent = round(effektiv * 100, 4)
    else:
        effektiv_prozent = round(zinssatz_prozent, 4)

    return {
        "endkapital": endkapital,
        "zinsen_gesamt": zinsen_gesamt,
        "eingezahlt_gesamt": round(gesamt_eingezahlt, 2),
        "effektiver_jahreszins_prozent": effektiv_prozent,
        "waehrung": "EUR",
        "laufzeit_jahre": jahre,
    }


# Demo-Modus, wenn nicht als MCP-Server gestartet
def demo() -> None:
    """Zeigt einige Beispielberechnungen, ohne MCP-Protokoll."""
    print("Demo-Modus, einige Beispielberechnungen:\n")

    print("1. Klassisch: 5000 EUR, 4%, 10 Jahre, jährlich verzinst")
    print(f"   {zinseszins_berechnen(5000, 4, 10)}")

    print("\n2. Monatliche Verzinsung (höherer effektiver Zins)")
    print(f"   {zinseszins_berechnen(5000, 4, 10, zinsperiode='monatlich')}")

    print("\n3. Mit jährlicher Einzahlung von 1200 EUR")
    print(f"   {zinseszins_berechnen(5000, 4, 10, jaehrliche_einzahlung=1200)}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    else:
        # Als MCP-Server starten
        server.run()
