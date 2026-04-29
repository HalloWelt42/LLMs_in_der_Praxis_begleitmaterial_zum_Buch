"""
Kapitel 5 - Beispiel 03: Semantische Suche mit Embeddings

Wir nehmen die Embeddings aus Beispiel 02 und nutzen sie für eine
semantische Suche. Schöner Effekt: Die Frage "Was macht das Haustier?"
findet die Hunde- und Katzen-Sätze, obwohl keiner das Wort "Haustier"
enthält - das ist der Witz an semantischer Suche.

Voraussetzung:
    pip install sentence-transformers numpy
"""
import numpy as np
from sentence_transformers import SentenceTransformer


def main() -> None:
    print("Lade Embedding-Modell...")
    modell = SentenceTransformer("BAAI/bge-m3")
    print("Modell bereit.\n")

    # Die durchsuchbaren Texte
    texte = [
        "Der Hund spielt im Garten",
        "Mein Hund jagt einen Ball",
        "Die Katze schläft auf dem Sofa",
        "Die Mehrwertsteuer beträgt 19%",
    ]

    # Vektoren der Texte (vorab, einmalig)
    vektoren = modell.encode(texte, normalize_embeddings=True)

    # Die Suchanfrage
    frage = "Was macht das Haustier?"
    print(f"Suchanfrage: {frage}\n")

    # Frage in den Vektorraum bringen
    frage_vektor = modell.encode([frage], normalize_embeddings=True)[0]

    # Ähnlichkeiten berechnen - bei normalisierten Vektoren
    # ist das Skalarprodukt schon die Kosinusähnlichkeit
    aehnlichkeiten = vektoren @ frage_vektor

    # Sortiert nach Ähnlichkeit ausgeben (-x für absteigend)
    print("Treffer (sortiert nach Ähnlichkeit):")
    print("-" * 60)
    for i in np.argsort(-aehnlichkeiten):
        print(f"  {aehnlichkeiten[i]:.3f} | {texte[i]}")

    print()
    print("Beachte: Die Hunde- und Katzen-Sätze landen oben,")
    print("obwohl das Wort 'Haustier' in keinem von ihnen vorkommt.")
    print("Das ist semantische Suche - das Modell versteht Bedeutung.")


if __name__ == "__main__":
    main()
