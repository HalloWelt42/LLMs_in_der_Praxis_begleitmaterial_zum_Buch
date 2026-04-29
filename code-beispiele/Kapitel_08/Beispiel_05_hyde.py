"""
Kapitel 8 - Beispiel 05: HyDE (Hypothetical Document Embeddings)

Trick gegen das "Frage vs. Antwort"-Mismatch: Das LLM schreibt eine
hypothetische Antwort auf die Frage. Diese Antwort wird dann zur Suche
verwendet, weil ihr Embedding eher echten Antworten ähnelt als die
Frage selbst.

Funktioniert besonders gut, wenn deine Quellen tendenziell aussagende
Texte sind (Dokumentation, Lehrbücher, Wikipedia).
"""

HYDE_PROMPT = """Schreibe einen kurzen, sachlichen Absatz, der
die folgende Frage beantwortet. Erfinde plausible Details, falls
nötig. Der Absatz wird zur Suche verwendet.

Frage: {frage}

Antwort-Absatz:"""


# Mock für die Demo
class MockLLM:
    def frage(self, prompt: str) -> str:
        if "Mehrwertsteuer in Deutschland" in prompt:
            return ("Die Mehrwertsteuer in Deutschland beträgt regulär "
                    "19 Prozent. Für bestimmte Güter wie Lebensmittel und "
                    "Bücher gilt der ermäßigte Satz von 7 Prozent. Die "
                    "Steuer wird auf Waren und Dienstleistungen erhoben.")
        return "Hypothetischer Absatz."


def hyde_suchtext(frage: str, llm) -> str:
    """Erzeugt eine hypothetische Antwort, die als Suchtext dient."""
    return llm.frage(HYDE_PROMPT.format(frage=frage))


def main() -> None:
    llm = MockLLM()
    frage = "Wie hoch ist die Mehrwertsteuer in Deutschland?"

    print(f"Originalfrage: {frage}\n")

    hypothese = hyde_suchtext(frage, llm)
    print("Hypothetische Antwort (vom LLM erfunden, zur Suche genutzt):")
    print("-" * 60)
    print(hypothese)
    print("-" * 60)

    print()
    print("Statt der kurzen Frage wird jetzt dieser längere Text in den")
    print("Vektorraum übersetzt und gegen die Wissensbasis gesucht.")
    print("Sein Embedding liegt geometrisch näher an echten Antworten.")
    print()
    print("Wichtig: Die Halluzinationen in der hypothetischen Antwort")
    print("sind hier kein Problem, weil wir den Text nur als Suchanfrage")
    print("benutzen, nicht als Antwort an den Nutzer ausgeben.")


if __name__ == "__main__":
    main()
