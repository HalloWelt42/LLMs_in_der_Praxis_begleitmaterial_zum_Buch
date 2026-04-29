"""
Kapitel 8 - Beispiel 02: Vollständige RAG-Pipeline mit Re-Ranking

Die zweistufige Suche: erst breit kandidaten holen (Hybrid-Suche),
dann mit Cross-Encoder feiner sortieren, dann nur die Top 5 in
den LLM-Prompt geben.

Hier mit Mocks, damit das Beispiel ohne Datenbank-Setup läuft.
In Kombination mit Kapitel 6 und 7 wird daraus die echte Pipeline.
"""
from dataclasses import dataclass
from sentence_transformers import CrossEncoder


# ------ Mocks für Demo-Zwecke ------

@dataclass
class Treffer:
    chunk_id: int
    score: float


def hybrid_suche(frage: str, top_k: int = 30) -> list[Treffer]:
    """Mock: liefert vorgefertigte Treffer mit Score."""
    daten = [
        (1, 0.91), (2, 0.87), (3, 0.85), (4, 0.83), (5, 0.79),
        (6, 0.77), (7, 0.74), (8, 0.71), (9, 0.68), (10, 0.65),
    ]
    return [Treffer(chunk_id=cid, score=s) for cid, s in daten[:top_k]]


KORPUS: dict[int, str] = {
    1: "Die Mehrwertsteuer in Deutschland beträgt regulär 19 Prozent.",
    2: "Bestimmte Lebensmittel werden mit 7 Prozent ermäßigt besteuert.",
    3: "Mieten sind grundsätzlich von der Umsatzsteuer befreit.",
    4: "Die Umsatzsteuer-Voranmeldung erfolgt monatlich oder quartalsweise.",
    5: "In Österreich gilt eine Mehrwertsteuer von 20 Prozent.",
    6: "Frankreich hat eine Mehrwertsteuer von 20 Prozent.",
    7: "Hunde sind treue Begleiter und brauchen Bewegung.",
    8: "Die Eigenkapitalquote ist eine zentrale Bilanzkennzahl.",
    9: "Katzen sind selbständige Tiere.",
    10: "Aktien sind Anteilsscheine an einer Aktiengesellschaft.",
}


def hole_text(chunk_id: int) -> str:
    return KORPUS[chunk_id]


class MockLLM:
    def frage(self, prompt: str) -> str:
        return ("Die Mehrwertsteuer in Deutschland beträgt regulär 19 Prozent. "
                "Für bestimmte Güter gilt der ermäßigte Satz von 7 Prozent.")


# ------ Die eigentliche Pipeline ------

RAG_PROMPT = """Beantworte die Frage auf Basis der folgenden Quellen:

{kontext}

Frage: {frage}
Antwort:"""


def beantworte_frage(frage: str, reranker: CrossEncoder, llm) -> str:
    """Komplette zweistufige Pipeline: Hybrid-Suche -> Re-Ranking -> LLM."""

    # 1. Breite Kandidaten-Auswahl
    kandidaten = hybrid_suche(frage, top_k=30)

    # 2. Volltexte aus den IDs holen
    kandidaten_texte = [hole_text(k.chunk_id) for k in kandidaten]

    # 3. Re-Ranking: Frage und jeden Kandidaten zusammen bewerten
    paare = [(frage, t) for t in kandidaten_texte]
    scores = reranker.predict(paare)
    sortiert = sorted(zip(kandidaten_texte, scores),
                      key=lambda x: -x[1])

    # 4. Top 5 in den LLM-Kontext packen
    top_kontext = "\n\n---\n\n".join(
        f"[Quelle {i + 1}]\n{text}"
        for i, (text, _) in enumerate(sortiert[:5])
    )

    # 5. Prompt bauen und LLM fragen
    prompt = RAG_PROMPT.format(kontext=top_kontext, frage=frage)
    return llm.frage(prompt)


def main() -> None:
    print("Lade Reranker (kann etwas dauern)...")
    reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")
    llm = MockLLM()

    frage = "Wie hoch ist die Mehrwertsteuer in Deutschland?"
    print(f"\nFrage: {frage}\n")

    antwort = beantworte_frage(frage, reranker, llm)
    print("Antwort:")
    print(antwort)


if __name__ == "__main__":
    main()
