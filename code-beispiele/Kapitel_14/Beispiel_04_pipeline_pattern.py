"""
Kapitel 14 - Beispiel 04: Pipeline statt Agent

Wenn die Reihenfolge der Schritte fest ist und nicht-deterministische
Entscheidungen unerwünscht sind, ist eine Pipeline besser als ein Agent.

Beispiel: Verkaufs-Zusammenfassung per E-Mail. Datum bestimmen, Daten
holen, zusammenfassen, schicken - das LLM ist nur in einem klar
abgegrenzten Schritt eingebunden (Zusammenfassung), der Rest ist
deterministischer Code.
"""
from datetime import date, timedelta


# ----- Mocks für Demo -----

class MockDatenbank:
    def verkaeufe(self, von: date, bis: date) -> list[dict]:
        return [
            {"datum": "2026-03-05", "produkt": "Widget A", "umsatz": 1200},
            {"datum": "2026-03-12", "produkt": "Widget B", "umsatz": 850},
            {"datum": "2026-03-21", "produkt": "Widget A", "umsatz": 1400},
        ]


class MockLLM:
    def frage(self, prompt: str) -> str:
        return ("Im März 2026 wurden insgesamt 3450 EUR Umsatz erzielt. "
                "Widget A führte mit 2600 EUR vor Widget B mit 850 EUR. "
                "Die stärkste Woche war die dritte Märzwoche.")


class MockEmailDienst:
    def sende(self, an: str, betreff: str, text: str) -> None:
        print(f"  [E-Mail an {an}]")
        print(f"  Betreff: {betreff}")
        print(f"  Text: {text}")


# ----- Hilfsfunktionen -----

def letzter_monat(heute: date | None = None) -> tuple[date, date]:
    """Liefert das Datum des ersten und letzten Tages des Vormonats."""
    heute = heute or date.today()
    erster_aktueller = heute.replace(day=1)
    letzter_vormonat = erster_aktueller - timedelta(days=1)
    erster_vormonat = letzter_vormonat.replace(day=1)
    return erster_vormonat, letzter_vormonat


# ----- Die Pipeline -----

def verkaufs_zusammenfassung_per_email(empfaenger: str) -> None:
    """Vier feste Schritte, in genau dieser Reihenfolge."""
    datenbank = MockDatenbank()
    llm = MockLLM()
    mail = MockEmailDienst()

    # 1. Datum bestimmen (deterministisch, kein LLM)
    von, bis = letzter_monat()
    print(f"  [1] Zeitraum: {von} bis {bis}")

    # 2. Daten holen (Tool-Aufruf, klar definiert)
    daten = datenbank.verkaeufe(von, bis)
    print(f"  [2] {len(daten)} Datensätze geladen")

    # 3. Zusammenfassung mit LLM (der einzige unsichere Schritt)
    zusammenfassung = llm.frage(
        f"Fasse diese Verkaufsdaten in 5 Sätzen zusammen: {daten}"
    )
    print(f"  [3] Zusammenfassung erzeugt")

    # 4. E-Mail schicken (Tool-Aufruf)
    mail.sende(
        an=empfaenger,
        betreff=f"Verkaufsbericht {von} bis {bis}",
        text=zusammenfassung,
    )
    print(f"  [4] E-Mail verschickt")


def main() -> None:
    print("Pipeline-Pattern: feste Schrittfolge\n")
    verkaufs_zusammenfassung_per_email("chef@firma.example")
    print()
    print("Vorteile gegenüber Agent:")
    print("  - Reihenfolge garantiert: nie Mail vor Datenabruf.")
    print("  - Testbar: jeder Schritt einzeln prüfbar.")
    print("  - Vorhersagbare Kosten und Laufzeit.")
    print("  - LLM hat klar begrenzten Verantwortungsbereich.")


if __name__ == "__main__":
    main()
