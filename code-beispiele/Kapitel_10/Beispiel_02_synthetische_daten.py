"""
Kapitel 10 - Beispiel 02: Synthetische Trainingsdaten erzeugen

Wenn du nicht 200 echte Rechnungen hast, kannst du sie vom LLM erfinden
lassen. Wichtig: ein starkes Modell als Generator, hohe Temperatur für
Variation, und stichprobenartige manuelle Kontrolle.

Skript zeigt das Pattern. In der echten Anwendung ersetzt du den
MockLLM durch einen Anthropic- oder OpenAI-Client.
"""
import json
import random
from pathlib import Path


SYNTH_PROMPT = """Erzeuge ein Trainingsbeispiel für eine
Aufgabe zur Daten-Extraktion aus deutschen Rechnungen.

Format: JSON-Objekt mit den Schlüsseln 'rechnungstext' und
'extraktion'. Der Rechnungstext soll natürlich variieren
(Formulierung, Reihenfolge, Detailtiefe). Die Extraktion ist
ein Objekt mit 'nummer', 'datum' (ISO-Format), 'betrag' (Zahl),
'waehrung'.

Variiere bei jedem Beispiel: Phrasing, Datumsformat im Input,
Betragshöhe (zwischen 10 und 5000 EUR), Rechnungsnummer-Format.

Antworte ausschließlich mit dem JSON, keine Erklärung."""


# Mock-LLM für Demo - ersetze in der Praxis durch echten API-Client
class MockLLM:
    """Simuliert ein LLM, das Rechnungen erfindet."""

    NUMMERN = ["RE-2024-001", "4711", "INV/2024/55", "2024-A-99",
               "B-1234", "RG-789"]
    PHRASEN = [
        "Rechnung Nr. {nr} vom {datum}, Betrag: {betrag} EUR",
        "Beleg {nr}, ausgestellt am {datum}, Summe: {betrag} €",
        "Invoice {nr} dated {datum}, total: EUR {betrag}",
        "Rechnungsnummer: {nr}\nDatum: {datum}\nGesamtbetrag: {betrag} EUR",
    ]

    def frage(self, prompt: str, temperatur: float = 0.9) -> str:
        nr = random.choice(self.NUMMERN)
        betrag = round(random.uniform(10, 5000), 2)
        datum_iso = (f"2024-{random.randint(1, 12):02d}-"
                     f"{random.randint(1, 28):02d}")

        rechnungstext = random.choice(self.PHRASEN).format(
            nr=nr, datum=datum_iso, betrag=f"{betrag:.2f}".replace(".", ",")
        )

        beispiel = {
            "rechnungstext": rechnungstext,
            "extraktion": {
                "nummer": nr,
                "datum": datum_iso,
                "betrag": betrag,
                "waehrung": "EUR",
            },
        }
        return json.dumps(beispiel, ensure_ascii=False)


def synth_beispiele(llm, n: int = 100) -> list[dict]:
    """Erzeugt n synthetische Trainingsbeispiele.

    Robust gegen kaputte LLM-Outputs: try/except um den Parser.
    """
    beispiele = []
    for _ in range(n):
        antwort = llm.frage(SYNTH_PROMPT, temperatur=0.9)
        try:
            beispiel = json.loads(antwort)
            beispiele.append(beispiel)
        except json.JSONDecodeError:
            # Gelegentlich antwortet das Modell schlecht - überspringen
            continue
    return beispiele


def main() -> None:
    print("Erzeuge synthetische Trainingsbeispiele...")
    llm = MockLLM()
    beispiele = synth_beispiele(llm, n=10)

    print(f"Erzeugt: {len(beispiele)} Beispiele\n")

    # Erstes anzeigen
    print("Beispiel:")
    print("-" * 60)
    print(json.dumps(beispiele[0], indent=2, ensure_ascii=False))
    print()

    # Als JSONL speichern
    output = Path("synthetische_beispiele.jsonl")
    with output.open("w", encoding="utf-8") as f:
        for beispiel in beispiele:
            json.dump(beispiel, f, ensure_ascii=False)
            f.write("\n")
    print(f"Gespeichert nach: {output}")

    print()
    print("Wichtig: Vor dem Training stichprobenartig prüfen.")
    print("Synthetische Daten enthalten oft subtile Fehler oder Verzerrungen.")
    print("Mit einem starken Lehrer-Modell (Claude Opus, GPT-4)")
    print("ist die Qualität meist akzeptabel, aber nicht perfekt.")


if __name__ == "__main__":
    main()
