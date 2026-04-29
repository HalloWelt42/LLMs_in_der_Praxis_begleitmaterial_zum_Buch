"""
Kapitel 13 - Beispiel 05: Kompletter Finanz-Spezialisten-MCP-Server

Alle drei Tools (Zinseszins, Bilanz-Prüfer, MwSt) zusammen in einem
Server. Das ist die Datei, die du in Claude Desktop einträgst und
die im Buch als Bilanz-/Zinseszinsrechner-Beispiel ausführlich gezeigt wird.

Voraussetzung:
    pip install mcp pydantic

Starten:
    python Beispiel_05_kompletter_server.py

In Claude Desktop einbinden:
    Konfigurationsdatei erweitern um den Eintrag:
    {
        "mcpServers": {
            "finanz-spezialisten": {
                "command": "python",
                "args": ["/voller/pfad/zu/Beispiel_05_kompletter_server.py"]
            }
        }
    }
"""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from typing import Literal


server = FastMCP("Finanz-Spezialisten")


# ----- Datenmodelle -----

class Bilanzposten(BaseModel):
    """Ein einzelner Posten in der Bilanz."""
    bezeichnung: str = Field(..., description="Name des Postens, z.B. 'Maschinen'.")
    betrag: float = Field(..., description="Wert in Euro. Muss >= 0 sein.")


# ----- Tool 1: Zinseszins-Rechner -----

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
        jahre: Laufzeit in vollen Jahren. Muss >= 0 und <= 100 sein.
        zinsperiode: Wie oft im Jahr Zinsen kapitalisiert werden.
        jaehrliche_einzahlung: Sonderzahlung pro Jahr, Default 0.

    Returns:
        Dictionary mit Endkapital, Zinsen, Eingezahltem und effektivem Jahreszins.
    """
    if kapital < 0:
        raise ValueError("kapital muss >= 0 sein.")
    if jahre < 0 or jahre > 100:
        raise ValueError("jahre muss zwischen 0 und 100 liegen.")

    perioden_pro_jahr = {
        "jaehrlich": 1, "halbjaehrlich": 2,
        "vierteljaehrlich": 4, "monatlich": 12,
    }[zinsperiode]

    zins_pro_periode = (zinssatz_prozent / 100) / perioden_pro_jahr
    aktuelles_kapital = kapital
    gesamt_eingezahlt = kapital

    for _ in range(jahre):
        if jaehrliche_einzahlung > 0:
            aktuelles_kapital += jaehrliche_einzahlung
            gesamt_eingezahlt += jaehrliche_einzahlung
        for _ in range(perioden_pro_jahr):
            aktuelles_kapital *= (1 + zins_pro_periode)

    endkapital = round(aktuelles_kapital, 2)
    zinsen_gesamt = round(endkapital - gesamt_eingezahlt, 2)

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


# ----- Tool 2: Bilanz-Prüfer -----

@server.tool()
def bilanz_pruefen(
    anlagevermoegen: list[Bilanzposten],
    umlaufvermoegen: list[Bilanzposten],
    eigenkapital: list[Bilanzposten],
    fremdkapital: list[Bilanzposten],
) -> dict:
    """Prüft eine Bilanz auf Ausgeglichenheit und liefert Summen.

    Verwende dieses Tool, wenn du Bilanzdaten zusammenfassen,
    prüfen oder Differenzen zwischen Aktiv- und Passivseite finden sollst.

    Args:
        anlagevermoegen: Aktiv-Posten Anlagevermögen.
        umlaufvermoegen: Aktiv-Posten Umlaufvermögen.
        eigenkapital: Eigenkapital-Posten der Passivseite.
        fremdkapital: Fremdkapital-Posten der Passivseite.

    Returns:
        Dictionary mit Summen, Aktiva-/Passiva-Total, Differenz, Status,
        Bewertung und Eigenkapitalquote.
    """
    alle_posten = (anlagevermoegen + umlaufvermoegen
                   + eigenkapital + fremdkapital)
    for p in alle_posten:
        if p.betrag < 0:
            raise ValueError(
                f"Posten '{p.bezeichnung}' hat negativen Betrag. "
                f"Korrigiere oder benutze Hilfsposten für negative Werte."
            )

    summe_av = sum(p.betrag for p in anlagevermoegen)
    summe_uv = sum(p.betrag for p in umlaufvermoegen)
    summe_ek = sum(p.betrag for p in eigenkapital)
    summe_fk = sum(p.betrag for p in fremdkapital)

    aktiva = summe_av + summe_uv
    passiva = summe_ek + summe_fk
    differenz = round(aktiva - passiva, 2)

    if abs(differenz) < 0.01:
        status = "ausgeglichen"
        bewertung = "Aktiva und Passiva stimmen überein."
    else:
        status = "unausgeglichen"
        bewertung = (
            f"Differenz von {differenz:.2f} EUR. "
            f"Aktiva {'größer' if differenz > 0 else 'kleiner'} als Passiva."
        )

    ek_quote = round(summe_ek / passiva * 100, 2) if passiva > 0 else None

    return {
        "summen": {
            "anlagevermoegen": round(summe_av, 2),
            "umlaufvermoegen": round(summe_uv, 2),
            "eigenkapital": round(summe_ek, 2),
            "fremdkapital": round(summe_fk, 2),
        },
        "aktiva_gesamt": round(aktiva, 2),
        "passiva_gesamt": round(passiva, 2),
        "differenz": differenz,
        "status": status,
        "bewertung": bewertung,
        "eigenkapitalquote_prozent": ek_quote,
        "waehrung": "EUR",
    }


# ----- Tool 3: MwSt-Aufschlüsseler -----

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
        steuersatz_prozent: Mehrwertsteuersatz in Prozent (default 19).
        art: Ob 'betrag' brutto oder netto ist.

    Returns:
        Dictionary mit netto, mwst_betrag, brutto, Steuersatz und Währung.
    """
    if betrag < 0:
        raise ValueError("betrag muss >= 0 sein.")
    if steuersatz_prozent < 0:
        raise ValueError("steuersatz_prozent muss >= 0 sein.")

    satz = steuersatz_prozent / 100

    if art == "brutto":
        brutto = betrag
        netto = brutto / (1 + satz)
    else:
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


if __name__ == "__main__":
    server.run()
