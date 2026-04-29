"""
Kapitel 10 - Beispiel 01: Trainingsdaten im Chat-Format

JSONL-Datei: eine Zeile pro Trainingsbeispiel. Jede Zeile ist ein
JSON-Objekt mit einem 'messages'-Array - dem üblichen Chat-Format.

Dieses Skript erzeugt eine kleine Beispiel-Datei und gibt sie aus.
Für ein echtes Training brauchst du mindestens 200 saubere Beispiele
(siehe Buch, Kapitel 10).
"""
import json
from pathlib import Path


SYSTEM_PROMPT = "Du extrahierst Daten aus Rechnungen."


# Eine Sammlung von Beispiel-Trainingsdaten
TRAININGS_BEISPIELE = [
    {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": "Rechnung Nr. 4711 vom 12.05.2024, "
                        "Betrag 199,00 EUR"},
            {"role": "assistant",
             "content": '{"nummer": "4711", "datum": "2024-05-12", '
                        '"betrag": 199.0, "waehrung": "EUR"}'},
        ]
    },
    {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": "Beleg 2024-A-0023, ausgestellt am 3. Juni 2024, "
                        "Summe: 47,50 €"},
            {"role": "assistant",
             "content": '{"nummer": "2024-A-0023", "datum": "2024-06-03", '
                        '"betrag": 47.5, "waehrung": "EUR"}'},
        ]
    },
    {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": "Invoice 99-X, dated 15 July 2024, total: USD 1250"},
            {"role": "assistant",
             "content": '{"nummer": "99-X", "datum": "2024-07-15", '
                        '"betrag": 1250.0, "waehrung": "USD"}'},
        ]
    },
]


def schreibe_jsonl(pfad: Path, beispiele: list) -> None:
    """Schreibt Beispiele als JSONL (eine Zeile pro Datensatz)."""
    with pfad.open("w", encoding="utf-8") as f:
        for beispiel in beispiele:
            json.dump(beispiel, f, ensure_ascii=False)
            f.write("\n")


def main() -> None:
    output = Path("trainingsdaten_beispiel.jsonl")
    schreibe_jsonl(output, TRAININGS_BEISPIELE)

    print(f"Geschrieben: {output} ({len(TRAININGS_BEISPIELE)} Beispiele)")
    print()
    print("Inhalt der Datei:")
    print("-" * 60)
    with output.open("r", encoding="utf-8") as f:
        for i, zeile in enumerate(f, 1):
            print(f"\n[Zeile {i}]")
            # Pretty-Print für die Anzeige
            obj = json.loads(zeile)
            print(json.dumps(obj, indent=2, ensure_ascii=False))

    print()
    print("Für ein echtes Training brauchst du:")
    print("- Mindestens 200 saubere Beispiele")
    print("- Variation in den Inputs (verschiedene Formulierungen)")
    print("- Konsistenz in den Outputs (immer gleiches JSON-Schema)")
    print("- Edge Cases (ungewöhnliche Formate, fehlende Felder)")


if __name__ == "__main__":
    main()
