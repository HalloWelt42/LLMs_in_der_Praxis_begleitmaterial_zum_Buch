"""
Kapitel 13 - Beispiel 03: Bilanz-Prüfer als MCP-Tool

Prüft eine Bilanz auf Ausgeglichenheit (Aktiva = Passiva), liefert
Summen je Bereich und die Eigenkapitalquote als Bonus.

pydantic.BaseModel sorgt dafür, dass jeder Bilanzposten als
strukturiertes Objekt ankommt - das LLM muss valide Daten liefern.

Voraussetzung:
    pip install mcp pydantic

Starten als MCP-Server:
    python Beispiel_03_bilanz_pruefer.py

Demo-Modus:
    python Beispiel_03_bilanz_pruefer.py demo
"""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field


server = FastMCP("Bilanz-Tool")


class Bilanzposten(BaseModel):
    """Ein einzelner Posten in der Bilanz."""
    bezeichnung: str = Field(..., description="Name des Postens, z.B. 'Maschinen'.")
    betrag: float = Field(..., description="Wert in Euro. Muss >= 0 sein.")


@server.tool()
def bilanz_pruefen(
    anlagevermoegen: list[Bilanzposten],
    umlaufvermoegen: list[Bilanzposten],
    eigenkapital: list[Bilanzposten],
    fremdkapital: list[Bilanzposten],
) -> dict:
    """Prüft eine Bilanz auf Ausgeglichenheit und liefert Summen.

    Verwende dieses Tool, wenn du Bilanzdaten zusammenfassen,
    prüfen oder Differenzen zwischen Aktiv- und Passivseite
    finden sollst.

    Args:
        anlagevermoegen: Liste der Aktiv-Posten des Anlagevermögens
            (Sachanlagen, immaterielle Werte, Beteiligungen).
        umlaufvermoegen: Liste der Aktiv-Posten des Umlaufvermögens
            (Vorräte, Forderungen, Liquide Mittel).
        eigenkapital: Liste der Eigenkapital-Posten der Passivseite
            (gezeichnetes Kapital, Rücklagen, Bilanzgewinn).
        fremdkapital: Liste der Fremdkapital-Posten der Passivseite
            (Verbindlichkeiten, Rückstellungen, Darlehen).

    Returns:
        Ein Dictionary mit den Summen je Bereich, der Aktiva-/Passiva-
        Summen, der Differenz, einem Status ('ausgeglichen' oder
        'unausgeglichen') und einer kurzen textuellen Bewertung.
    """
    # Validierung der Beträge
    alle_posten = (anlagevermoegen + umlaufvermoegen
                   + eigenkapital + fremdkapital)
    for p in alle_posten:
        if p.betrag < 0:
            raise ValueError(
                f"Posten '{p.bezeichnung}' hat negativen Betrag. "
                f"Korrigiere oder benutze Hilfsposten für negative Werte."
            )

    # Summen berechnen
    summe_av = sum(p.betrag for p in anlagevermoegen)
    summe_uv = sum(p.betrag for p in umlaufvermoegen)
    summe_ek = sum(p.betrag for p in eigenkapital)
    summe_fk = sum(p.betrag for p in fremdkapital)

    aktiva = summe_av + summe_uv
    passiva = summe_ek + summe_fk
    differenz = round(aktiva - passiva, 2)

    # Bewertung, Toleranz für Rundungsfehler 1 Cent
    if abs(differenz) < 0.01:
        status = "ausgeglichen"
        bewertung = "Aktiva und Passiva stimmen überein."
    else:
        status = "unausgeglichen"
        bewertung = (
            f"Differenz von {differenz:.2f} EUR. "
            f"Aktiva {'größer' if differenz > 0 else 'kleiner'} "
            f"als Passiva."
        )

    # Eigenkapitalquote als Bonus
    if passiva > 0:
        ek_quote = round(summe_ek / passiva * 100, 2)
    else:
        ek_quote = None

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


def demo() -> None:
    """Demo mit einer fiktiven Bilanz."""
    av = [
        Bilanzposten(bezeichnung="Grundstücke", betrag=200000),
        Bilanzposten(bezeichnung="Maschinen", betrag=150000),
    ]
    uv = [
        Bilanzposten(bezeichnung="Vorräte", betrag=80000),
        Bilanzposten(bezeichnung="Forderungen", betrag=120000),
        Bilanzposten(bezeichnung="Bank", betrag=50000),
    ]
    ek = [
        Bilanzposten(bezeichnung="Gezeichnetes Kapital", betrag=100000),
        Bilanzposten(bezeichnung="Rücklagen", betrag=80000),
        Bilanzposten(bezeichnung="Bilanzgewinn", betrag=20000),
    ]
    fk = [
        Bilanzposten(bezeichnung="Bankdarlehen", betrag=300000),
        Bilanzposten(bezeichnung="Lieferantenverbindlichkeiten", betrag=100000),
    ]

    ergebnis = bilanz_pruefen(av, uv, ek, fk)
    import json
    print("Bilanz-Prüfung:")
    print(json.dumps(ergebnis, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    else:
        server.run()
