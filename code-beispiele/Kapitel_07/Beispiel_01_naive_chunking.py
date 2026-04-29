"""
Kapitel 7 - Beispiel 01: Naive Chunking mit fester Größe

Die einfachste Variante: Text alle N Zeichen abschneiden, mit etwas
Überlappung damit Sätze nicht in der Mitte zerrissen werden.

Funktioniert oft als Baseline schon erstaunlich gut, hat aber Schwächen
bei längeren strukturierten Dokumenten.
"""


def chunke_fest(text: str, groesse: int = 500, ueberlapp: int = 50) -> list[str]:
    """Schneidet Text in Chunks fester Größe (in Zeichen).

    Sehr simpel, aber oft als Baseline ausreichend.

    Args:
        text: Der zu zerlegende Text.
        groesse: Maximale Chunk-Größe in Zeichen.
        ueberlapp: Wie viele Zeichen sich zwischen Chunks überlappen.
    """
    chunks = []
    schritt = groesse - ueberlapp
    for start in range(0, len(text), schritt):
        ende = start + groesse
        chunks.append(text[start:ende])
        if ende >= len(text):
            break
    return chunks


def main() -> None:
    # Ein Beispieltext (mehrere Absätze)
    text = """Die Mehrwertsteuer in Deutschland beträgt regulär 19 Prozent.
Sie wird auf die meisten Waren und Dienstleistungen erhoben.

Für bestimmte Güter wie Lebensmittel und Bücher gilt der ermäßigte
Satz von 7 Prozent. Auch der öffentliche Personennahverkehr profitiert
von dieser Reduzierung.

Bestimmte Leistungen sind ganz von der Umsatzsteuer befreit.
Dazu gehören zum Beispiel Mieten und ärztliche Heilbehandlungen.

Die Differenz zwischen der gezahlten und der vereinnahmten
Mehrwertsteuer wird beim Finanzamt angemeldet."""

    print(f"Originaltext: {len(text)} Zeichen\n")

    chunks = chunke_fest(text, groesse=200, ueberlapp=30)

    print(f"In {len(chunks)} Chunks zerlegt:")
    print("=" * 60)
    for i, chunk in enumerate(chunks, 1):
        print(f"\n[Chunk {i}, {len(chunk)} Zeichen]")
        print(chunk)


if __name__ == "__main__":
    main()
