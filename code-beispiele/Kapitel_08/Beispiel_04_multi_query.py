"""
Kapitel 8 - Beispiel 04: Multi-Query Retrieval

Statt einer Suchanfrage erzeugt das LLM mehrere Varianten der Frage,
jede zielt auf einen anderen Aspekt. Die Treffer aller Varianten werden
zusammengeführt - das verbreitert die Recall-Basis.

Besonders nützlich, wenn die Nutzerfrage mehrere Aspekte hat oder
mit unterschiedlichen Begriffen gefasst werden könnte.
"""

MULTI_QUERY_PROMPT = """Generiere drei verschiedene, fokussierte
Suchanfragen, die die folgende Nutzerfrage abdecken. Jede Anfrage
auf einer eigenen Zeile, ohne Nummerierung oder Erklärung.

Nutzerfrage: {frage}

Suchanfragen:"""


# Mock-LLM mit vorgefertigten Multi-Query-Antworten
class MockLLM:
    def frage(self, prompt: str) -> str:
        if "Wie funktioniert die Besteuerung von Aktien?" in prompt:
            return ("Abgeltungssteuer auf Kapitalerträge in Deutschland\n"
                    "Spekulationsfrist Aktien Steuer\n"
                    "Verlustverrechnung bei Aktiengeschäften")
        return "Suchanfrage 1\nSuchanfrage 2\nSuchanfrage 3"


def multi_query(frage: str, llm) -> list[str]:
    """Lässt das LLM mehrere Suchanfrage-Varianten generieren."""
    antwort = llm.frage(MULTI_QUERY_PROMPT.format(frage=frage))
    return [zeile.strip() for zeile in antwort.split("\n")
            if zeile.strip()]


def main() -> None:
    llm = MockLLM()
    frage = "Wie funktioniert die Besteuerung von Aktien?"

    print(f"Originalfrage: {frage}\n")
    print("Generierte Suchanfragen:")
    print("-" * 60)

    anfragen = multi_query(frage, llm)
    for i, anfrage in enumerate(anfragen, 1):
        print(f"  {i}. {anfrage}")

    print()
    print("In der vollständigen Pipeline würden jetzt alle drei Anfragen")
    print("parallel die Suche fahren und die Treffer mit RRF kombiniert.")


if __name__ == "__main__":
    main()
