"""
Kapitel 7 - Beispiel 04: Text aus EPUB-Dateien extrahieren

EPUBs sind im Grunde ZIP-Archive mit HTML-Dateien drin. Mit ebooklib
und BeautifulSoup ziehen wir nur den Lesetext raus, ohne die Layout-
Reste, die uns sonst durcheinander bringen würden.

Voraussetzung:
    pip install ebooklib beautifulsoup4
"""
from ebooklib import epub
from bs4 import BeautifulSoup


# ITEM_DOCUMENT hat in ebooklib den numerischen Wert 9
ITEM_DOCUMENT = 9


def extrahiere_epub(pfad: str) -> str:
    """Liest ein EPUB ein und liefert den reinen Text aller Kapitel zurück."""
    buch = epub.read_epub(pfad)
    kapitel = []

    for item in buch.get_items_of_type(ITEM_DOCUMENT):
        suppe = BeautifulSoup(item.get_content(), "html.parser")
        # Nur die für uns interessanten Tags rausziehen
        text = "\n\n".join(
            tag.get_text(strip=True)
            for tag in suppe.find_all(["h1", "h2", "h3", "p"])
        )
        if text.strip():
            kapitel.append(text)

    return "\n\n".join(kapitel)


def main() -> None:
    import sys

    if len(sys.argv) != 2:
        print("Aufruf: python Beispiel_04_epub_extraktion.py <pfad-zur-epub>")
        print()
        print("Das Skript liest ein EPUB ein und gibt den reinen Lesetext aus.")
        print("Du kannst zum Testen ein beliebiges EPUB übergeben, zum Beispiel")
        print("ein gemeinfreies Buch von Project Gutenberg.")
        sys.exit(1)

    pfad = sys.argv[1]
    print(f"Lese EPUB: {pfad}")
    text = extrahiere_epub(pfad)

    print(f"\nExtrahierter Text: {len(text)} Zeichen\n")
    print("Erste 500 Zeichen:")
    print("-" * 60)
    print(text[:500])
    print("-" * 60)


if __name__ == "__main__":
    main()
