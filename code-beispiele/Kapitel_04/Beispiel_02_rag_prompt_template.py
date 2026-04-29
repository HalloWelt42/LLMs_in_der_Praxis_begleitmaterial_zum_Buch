"""
Kapitel 4 - Beispiel 02: Solides RAG-Prompt-Template

Das Standard-Muster für RAG-Prompts: klare Trennung zwischen Quellen und
Anweisungen, explizite Aufforderung zur Quellentreue, Fallback-Antwort
für den Fall, dass die Quellen die Frage nicht beantworten.
"""

RAG_PROMPT = """Du bist ein hilfreicher Assistent, der Fragen
auf Basis bereitgestellter Quellen beantwortet.

Quellen:
---
{kontext}
---

Anweisungen:
- Beantworte die Frage ausschließlich auf Basis der Quellen.
- Wenn die Antwort nicht aus den Quellen hervorgeht, sage:
  "Die Information ist in den vorliegenden Quellen nicht enthalten."
- Erfinde keine Details, die nicht in den Quellen stehen.
- Wenn du dich auf einen Auszug stützt, kannst du die
  Quellennummer nennen, z.B. [Quelle 2].

Frage: {frage}

Antwort:"""


def baue_prompt(frage: str, quellen: list[str]) -> str:
    """Setzt Quellen und Frage in das Template ein."""
    # Quellen mit Nummerierung versehen, damit das LLM sie zitieren kann
    nummerierte_quellen = "\n\n".join(
        f"[Quelle {i + 1}]\n{quelle}"
        for i, quelle in enumerate(quellen)
    )
    return RAG_PROMPT.format(kontext=nummerierte_quellen, frage=frage)


def main() -> None:
    quellen = [
        "Die Mehrwertsteuer in Deutschland beträgt regulär 19 Prozent.",
        "Für Lebensmittel und Bücher gilt der ermäßigte Satz von 7 Prozent.",
        "Bestimmte Leistungen wie Mieten sind von der Umsatzsteuer befreit.",
    ]

    frage = "Wie hoch ist die Mehrwertsteuer auf Bücher?"

    prompt = baue_prompt(frage, quellen)
    print("Generierter Prompt:")
    print("=" * 60)
    print(prompt)


if __name__ == "__main__":
    main()
