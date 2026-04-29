"""
Kapitel 6 - Beispiel 06: Reciprocal Rank Fusion (RRF)

RRF ist der Standard-Algorithmus, um mehrere Such-Ergebnislisten
zu einer kombinierten Liste zu verschmelzen. Robust, parameterlos
(ein einziger Parameter k mit empirisch gut funktionierendem Default 60).

Die Idee: Jedes Dokument bekommt für jede Liste, in der es vorkommt,
einen Score 1 / (k + Position). Position 1 -> 1/61, Position 2 -> 1/62 usw.
Die Scores aus allen Listen werden addiert.
"""


def rrf_kombinieren(listen: list[list[int]], k: int = 60) -> dict[int, float]:
    """Verschmilzt mehrere Treffer-Listen per Reciprocal Rank Fusion.

    Args:
        listen: Liste von Treffer-Listen. Jede innere Liste enthält IDs,
                sortiert von relevant zu weniger relevant.
        k: Glättungs-Parameter, üblicherweise 60.

    Returns:
        Dictionary {id: kombinierter_score}, höher ist besser.
    """
    scores: dict[int, float] = {}
    for liste in listen:
        for rang, doc_id in enumerate(liste, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1 / (k + rang)
    return scores


def main() -> None:
    # Beispiel: zwei verschiedene Suchverfahren liefern unterschiedliche
    # Reihenfolgen. RRF kombiniert sie zu einem Konsens-Ranking.
    bm25_treffer = [3, 1, 7, 2, 9]      # IDs in BM25-Reihenfolge
    vektor_treffer = [1, 5, 3, 8, 2]    # IDs in Vektor-Suche-Reihenfolge

    print("BM25-Liste:    ", bm25_treffer)
    print("Vektor-Liste:  ", vektor_treffer)
    print()

    scores = rrf_kombinieren([bm25_treffer, vektor_treffer])
    sortiert = sorted(scores.items(), key=lambda x: -x[1])

    print("Kombiniertes Ranking nach RRF:")
    print("-" * 40)
    for doc_id, score in sortiert:
        # Anzeigen, wo die ID in den Original-Listen stand
        bm25_pos = (bm25_treffer.index(doc_id) + 1
                    if doc_id in bm25_treffer else "-")
        vek_pos = (vektor_treffer.index(doc_id) + 1
                   if doc_id in vektor_treffer else "-")
        print(f"  ID {doc_id}: Score {score:.4f}  "
              f"(BM25: Pos {bm25_pos}, Vektor: Pos {vek_pos})")

    print()
    print("Beobachtung: ID 1 und 3 stehen in beiden Listen vorne")
    print("und gewinnen entsprechend das kombinierte Ranking.")


if __name__ == "__main__":
    main()
