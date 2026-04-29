"""
Kapitel 8 - Beispiel 03: Query Rewriting mit dem LLM

Nutzer formulieren Fragen umgangssprachlich. Eine vom LLM umformulierte
Variante eignet sich oft besser für die Suche, weil sie formellere
Begriffe verwendet, die eher in den Quelltexten stehen.

Ein typisches Pattern: "Wie viel zahl ich Steuer aufm Computer?" wird zu
"Mehrwertsteuer auf Elektronikgeräte in Deutschland".
"""

QUERY_REWRITE_PROMPT = """Formuliere die folgende Nutzerfrage in
eine präzise Suchanfrage um. Nutze formelle Begriffe, vermeide
Umgangssprache. Antworte nur mit der umgeformten Frage, keine
Erklärung.

Nutzerfrage: {frage}

Suchanfrage:"""


# Mock-LLM für Demo - in der echten Anwendung ist das z.B. ein Anthropic- oder
# OpenAI-Client.
class MockLLM:
    def __init__(self) -> None:
        # Vorgefertigte Antworten für die Demo
        self.antworten = {
            "Wie viel zahl ich Steuer aufm Computer?":
                "Mehrwertsteuersatz auf Elektronikgeräte in Deutschland",
            "Was kostet n Brötchen Steuer-mäßig?":
                "Mehrwertsteuersatz auf Backwaren in Deutschland",
        }

    def frage(self, prompt: str) -> str:
        # Nutzerfrage aus dem Prompt extrahieren
        for k, v in self.antworten.items():
            if k in prompt:
                return v
        return "Keine Antwort"


def rewrite(frage: str, llm) -> str:
    """Lässt das LLM die Frage in eine Suchanfrage umformulieren."""
    prompt = QUERY_REWRITE_PROMPT.format(frage=frage)
    return llm.frage(prompt).strip()


def main() -> None:
    llm = MockLLM()

    fragen = [
        "Wie viel zahl ich Steuer aufm Computer?",
        "Was kostet n Brötchen Steuer-mäßig?",
    ]

    print("Query Rewriting in Aktion:")
    print("=" * 70)
    for frage in fragen:
        umformuliert = rewrite(frage, llm)
        print(f"\nNutzerfrage:  {frage}")
        print(f"Suchanfrage:  {umformuliert}")

    print()
    print("Die formellere Version trifft die Begriffe in juristischen")
    print("oder Fachtexten viel zuverlässiger.")


if __name__ == "__main__":
    main()
