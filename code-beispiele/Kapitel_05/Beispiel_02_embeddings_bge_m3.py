"""
Kapitel 5 - Beispiel 02: Echte Embeddings mit BGE-M3

Hier benutzen wir ein echtes Embedding-Modell. BGE-M3 ist ein guter
Default für deutsche und mehrsprachige Anwendungen, 1024 Dimensionen,
läuft auf CPU und GPU.

Voraussetzung:
    pip install sentence-transformers
    (Beim ersten Aufruf wird das Modell heruntergeladen, ca. 2 GB)
"""
from sentence_transformers import SentenceTransformer


def main() -> None:
    print("Lade Embedding-Modell BGE-M3...")
    print("(Beim ersten Mal kann das einige Minuten dauern.)")
    modell = SentenceTransformer("BAAI/bge-m3")
    print("Modell geladen.\n")

    # Vier Beispieltexte aus zwei Themenwelten
    texte = [
        "Der Hund spielt im Garten",
        "Mein Hund jagt einen Ball",
        "Die Katze schläft auf dem Sofa",
        "Die Mehrwertsteuer beträgt 19%",
    ]

    print(f"Erzeuge Embeddings für {len(texte)} Texte...")
    # normalize_embeddings=True macht später das Skalarprodukt zur
    # Kosinusähnlichkeit, ohne dass wir noch durch Längen teilen müssen
    vektoren = modell.encode(texte, normalize_embeddings=True)

    print(f"Form der Vektor-Matrix: {vektoren.shape}")
    print(f"  -> {vektoren.shape[0]} Texte, "
          f"jeder als {vektoren.shape[1]}-dimensionaler Vektor\n")

    print("Erste 5 Werte des ersten Vektors:")
    print(f"  {vektoren[0][:5]}")


if __name__ == "__main__":
    main()
