"""
Kapitel 8 - Beispiel 01: Re-Ranking mit Cross-Encoder

Im Gegensatz zu Embedding-Modellen (Bi-Encoder) sieht ein Cross-Encoder
Frage und Kandidat gemeinsam an und liefert direkt eine Relevanz-Bewertung.
Genauer als Embedding-Ähnlichkeit, aber langsamer - deshalb nur auf einer
kleinen Auswahl von Kandidaten anwenden.

Voraussetzung:
    pip install sentence-transformers
"""
from sentence_transformers import CrossEncoder


def main() -> None:
    print("Lade Cross-Encoder BGE-Reranker-v2-M3...")
    print("(Beim ersten Mal Download ca. 2 GB)")
    reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")
    print("Modell bereit.\n")

    frage = "Wie hoch ist die Mehrwertsteuer in Deutschland?"

    # Vier Kandidaten mit unterschiedlicher Relevanz
    kandidaten = [
        "Die Mehrwertsteuer in Deutschland beträgt 19 Prozent.",
        "Hunde sind treue Begleiter und brauchen Bewegung.",
        "Die ermäßigte Mehrwertsteuer liegt bei 7 Prozent.",
        "In Österreich gilt eine Mehrwertsteuer von 20 Prozent.",
    ]

    # Paare bauen: (Frage, Kandidat)
    paare = [(frage, k) for k in kandidaten]
    scores = reranker.predict(paare)

    print(f"Frage: {frage}\n")
    print("Kandidaten nach Relevanz sortiert:")
    print("-" * 60)
    for kandidat, score in sorted(zip(kandidaten, scores),
                                  key=lambda x: -x[1]):
        print(f"  {score:7.3f} | {kandidat}")

    print()
    print("Beobachtung: Der Hunde-Satz bekommt einen sehr niedrigen Score,")
    print("der direkte Treffer landet ganz oben.")
    print("Der Österreich-Satz erwähnt zwar Mehrwertsteuer,")
    print("beantwortet aber nicht die Frage nach Deutschland.")


if __name__ == "__main__":
    main()
