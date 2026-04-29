"""
Kapitel 7 - Beispiel 03: Semantisches Chunking

Statt nur an Zeichen oder Sätzen zu schneiden, schauen wir uns an, wo
sich das Thema ändert: zwei aufeinanderfolgende Sätze, deren Embeddings
sich stark unterscheiden, sind ein guter Trennpunkt.

Voraussetzung:
    pip install sentence-transformers numpy
"""
import re
import numpy as np
from sentence_transformers import SentenceTransformer


def chunke_semantisch(text: str, modell, schwelle: float = 0.5) -> list[str]:
    """Schneidet Text an semantischen Grenzen.

    Sehr vereinfacht, zur Illustration.

    Args:
        text: Der zu zerlegende Text.
        modell: Embedding-Modell (sentence-transformers).
        schwelle: Ähnlichkeit unter diesem Wert -> Themenwechsel,
                  neuer Chunk wird gestartet.
    """
    # In Sätze splitten (sehr grob, mit Regex)
    saetze = re.split(r"(?<=[.!?])\s+", text)
    if len(saetze) < 2:
        return [text]

    vektoren = modell.encode(saetze, normalize_embeddings=True)
    chunks = [saetze[0]]

    for i in range(1, len(saetze)):
        # Ähnlichkeit zwischen Satz i und Satz i-1
        sim = float(np.dot(vektoren[i], vektoren[i - 1]))
        if sim > schwelle:
            # Ähnliches Thema: an aktuellen Chunk anhängen
            chunks[-1] += " " + saetze[i]
        else:
            # Themenwechsel: neuen Chunk starten
            chunks.append(saetze[i])

    return chunks


def main() -> None:
    print("Lade Modell...")
    modell = SentenceTransformer("BAAI/bge-m3")

    # Ein Text, in dem es zwei klare Themen gibt: Steuern und Hunde
    text = (
        "Die Mehrwertsteuer in Deutschland beträgt regulär 19 Prozent. "
        "Sie wird auf die meisten Waren und Dienstleistungen erhoben. "
        "Für Lebensmittel und Bücher gilt der ermäßigte Satz von 7 Prozent. "
        "Hunde sind treue Begleiter und brauchen täglich Bewegung. "
        "Sie kommunizieren über Körpersprache, Bellen und Gerüche. "
        "Die Erziehung beginnt am besten im Welpenalter."
    )

    print(f"\nOriginaltext, {len(text)} Zeichen, 6 Sätze")

    chunks = chunke_semantisch(text, modell, schwelle=0.5)

    print(f"\nIn {len(chunks)} Chunks zerlegt (an Themenwechseln):")
    print("=" * 60)
    for i, chunk in enumerate(chunks, 1):
        print(f"\n[Chunk {i}]")
        print(chunk)

    print()
    print("Beobachtung: Der Übergang von Steuern zu Hunden wurde erkannt")
    print("und führt zu einem natürlichen Chunk-Wechsel.")


if __name__ == "__main__":
    main()
