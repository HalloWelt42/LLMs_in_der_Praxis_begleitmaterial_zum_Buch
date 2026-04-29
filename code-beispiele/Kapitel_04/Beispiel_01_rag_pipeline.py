"""
Kapitel 4 - Beispiel 01: RAG-Pipeline (Pseudocode mit Mocks)

Die grundlegende Idee einer RAG-Pipeline: Frage entgegennehmen, relevante
Stellen suchen, in den Prompt einbauen, vom LLM beantworten lassen.

Hier mit Mock-Objekten gezeigt, damit das Skript ohne echte Modelle läuft.
In Kapitel 5 ff. wird das mit echten Embeddings und Suche gefüllt.
"""
from dataclasses import dataclass


# ---- Mock-Objekte (würden in der echten Anwendung durch echte Modelle ersetzt) ----

@dataclass
class Treffer:
    text: str
    score: float


class MockEmbeddingModell:
    """Tut so, als würde es einen Vektor erzeugen."""
    def encode(self, text: str) -> list[float]:
        # In echt: ein 1024-dimensionaler Vektor
        return [0.1, 0.2, 0.3]


class MockVektorDB:
    """Tut so, als hätte sie einen Index mit Treffern."""
    def __init__(self) -> None:
        self.daten = [
            "Die Mehrwertsteuer in Deutschland beträgt 19 Prozent.",
            "Die ermäßigte Mehrwertsteuer liegt bei 7 Prozent.",
            "Hunde sind treue Begleiter und brauchen Bewegung.",
        ]

    def suche(self, vektor: list[float], top_k: int = 5) -> list[Treffer]:
        # In echt: Ähnlichkeitssuche im Vektorraum
        return [Treffer(text=t, score=0.9 - i * 0.1)
                for i, t in enumerate(self.daten[:top_k])]


class MockLLM:
    """Tut so, als würde es eine Antwort generieren."""
    def frage(self, prompt: str) -> str:
        # In echt: Aufruf an OpenAI/Anthropic/lokales Modell
        return "Die Mehrwertsteuer in Deutschland beträgt 19 Prozent (regulär)."


# ---- Die eigentliche RAG-Pipeline ----

embedding_modell = MockEmbeddingModell()
vektor_db = MockVektorDB()
llm = MockLLM()


def antworte(frage: str) -> str:
    """Vier Schritte: Vektor erzeugen, suchen, Kontext bauen, generieren."""

    # 1. Suchvektor aus der Frage erzeugen
    frage_vektor = embedding_modell.encode(frage)

    # 2. Index durchsuchen
    treffer = vektor_db.suche(frage_vektor, top_k=3)

    # 3. Kontext zusammenbauen
    kontext = "\n\n".join(t.text for t in treffer)
    prompt = f"""Hier sind relevante Auszüge:

{kontext}

Frage: {frage}

Antworte basierend auf den Auszügen. Wenn die Antwort
nicht aus den Auszügen hervorgeht, sage das ehrlich."""

    # 4. LLM antworten lassen
    return llm.frage(prompt)


def main() -> None:
    frage = "Wie hoch ist die Mehrwertsteuer in Deutschland?"
    print(f"Frage: {frage}")
    print()

    antwort = antworte(frage)
    print(f"Antwort: {antwort}")


if __name__ == "__main__":
    main()
