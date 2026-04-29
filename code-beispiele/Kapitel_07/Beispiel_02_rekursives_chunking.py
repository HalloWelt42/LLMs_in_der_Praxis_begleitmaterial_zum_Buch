"""
Kapitel 7 - Beispiel 02: Rekursives Chunking entlang von Trennstellen

Besser als naive Aufteilung: Erst an Absätzen trennen, wenn ein Stück
zu groß bleibt an Sätzen, dann an Wörtern. So werden semantische Einheiten
nach Möglichkeit zusammengehalten.

Diese Strategie wird auch in LangChain unter dem Namen
RecursiveCharacterTextSplitter verwendet.
"""


def chunke_rekursiv(
    text: str,
    groesse: int = 800,
    ueberlapp: int = 100,
    trenner: tuple = ("\n\n", "\n", ". ", " ", ""),
) -> list[str]:
    """Vereinfachte rekursive Zerlegung.

    Geht die Trenner der Reihe nach durch und versucht, an der ersten
    natürlichen Trennstelle zu schneiden, an der die Stücke unter der
    gewünschten Größe bleiben.
    """
    if len(text) <= groesse:
        return [text]

    # Trenner der Reihe nach probieren
    for trenner_zeichen in trenner:
        if trenner_zeichen and trenner_zeichen in text:
            teile = text.split(trenner_zeichen)
            chunks = []
            aktuell = ""
            for teil in teile:
                kandidat = (aktuell + trenner_zeichen + teil
                            if aktuell else teil)
                if len(kandidat) <= groesse:
                    aktuell = kandidat
                else:
                    if aktuell:
                        chunks.append(aktuell)
                    if len(teil) <= groesse:
                        aktuell = teil
                    else:
                        # Rekursion für ein einzelnes zu großes Teil:
                        # nochmal mit kleinerem Trenner zerlegen
                        chunks.extend(chunke_rekursiv(
                            teil, groesse, ueberlapp, trenner))
                        aktuell = ""
            if aktuell:
                chunks.append(aktuell)
            return chunks

    # Notfall: harter Schnitt nach Größe
    return [text[i:i + groesse]
            for i in range(0, len(text), groesse - ueberlapp)]


def main() -> None:
    text = """Die Mehrwertsteuer in Deutschland beträgt regulär 19 Prozent.
Sie wird auf die meisten Waren und Dienstleistungen erhoben.

Für bestimmte Güter wie Lebensmittel und Bücher gilt der ermäßigte
Satz von 7 Prozent. Auch der öffentliche Personennahverkehr profitiert
von dieser Reduzierung.

Bestimmte Leistungen sind ganz von der Umsatzsteuer befreit.
Dazu gehören zum Beispiel Mieten und ärztliche Heilbehandlungen.

Die Differenz zwischen der gezahlten und der vereinnahmten Mehrwertsteuer
wird beim Finanzamt angemeldet."""

    print(f"Originaltext: {len(text)} Zeichen\n")

    chunks = chunke_rekursiv(text, groesse=200)

    print(f"In {len(chunks)} Chunks zerlegt (an natürlichen Grenzen):")
    print("=" * 60)
    for i, chunk in enumerate(chunks, 1):
        print(f"\n[Chunk {i}, {len(chunk)} Zeichen]")
        print(chunk)


if __name__ == "__main__":
    main()
