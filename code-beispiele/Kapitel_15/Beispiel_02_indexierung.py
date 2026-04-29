"""
Kapitel 15 - Beispiel 02: Indexierungs-Modul

Liest EPUBs und PDFs aus einem Verzeichnis, chunkt sie pro Kapitel,
erzeugt Embeddings im Batch und schreibt alles in die in Beispiel 01
angelegte Datenbank.

Voraussetzung:
    pip install sqlite-vec sentence-transformers ebooklib beautifulsoup4 pypdf
    Beispiel_01_db_init.py muss laufbereit sein.
"""
import sqlite3
import struct
from pathlib import Path

import sqlite_vec
from sentence_transformers import SentenceTransformer
from ebooklib import epub
from bs4 import BeautifulSoup


ITEM_DOCUMENT = 9
DB_PFAD = "wissen.db"

# Modell global laden, damit es nicht bei jedem Aufruf neu geladen wird
EMB_MODELL = SentenceTransformer("BAAI/bge-m3")


def packe_vektor(vek) -> bytes:
    """Float-Vektor in Bytes für sqlite-vec."""
    return struct.pack(f"{len(vek)}f", *vek)


def chunke_rekursiv(text: str, groesse: int = 2000,
                    ueberlapp: int = 200) -> list[str]:
    """Rekursive Zerlegung an natürlichen Grenzen."""
    if len(text) <= groesse:
        return [text]
    for trenner in ("\n\n", "\n", ". ", " "):
        if trenner in text:
            teile = text.split(trenner)
            chunks: list[str] = []
            aktuell = ""
            for teil in teile:
                kandidat = aktuell + trenner + teil if aktuell else teil
                if len(kandidat) <= groesse:
                    aktuell = kandidat
                else:
                    if aktuell:
                        chunks.append(aktuell)
                    if len(teil) <= groesse:
                        aktuell = teil
                    else:
                        chunks.extend(chunke_rekursiv(teil, groesse, ueberlapp))
                        aktuell = ""
            if aktuell:
                chunks.append(aktuell)
            return chunks
    return [text[i:i + groesse]
            for i in range(0, len(text), groesse - ueberlapp)]


def extrahiere_epub_mit_kapiteln(pfad: str) -> list[tuple[str, str]]:
    """Liefert eine Liste von (kapitel_titel, text)-Paaren."""
    buch = epub.read_epub(pfad)
    ergebnis = []
    for item in buch.get_items_of_type(ITEM_DOCUMENT):
        suppe = BeautifulSoup(item.get_content(), "html.parser")

        titel_tag = suppe.find(["h1", "h2", "h3"])
        kapitel_titel = titel_tag.get_text(strip=True) if titel_tag else "Ohne Titel"

        text = "\n\n".join(
            tag.get_text(strip=True)
            for tag in suppe.find_all(["h1", "h2", "h3", "p"])
        )
        if text.strip():
            ergebnis.append((kapitel_titel, text))
    return ergebnis


def extrahiere_pdf(pfad: str) -> list[tuple[str, str]]:
    """Sehr einfach: alles als ein Pseudo-Kapitel."""
    from pypdf import PdfReader
    reader = PdfReader(pfad)
    text = "\n\n".join(seite.extract_text() or "" for seite in reader.pages)
    return [("PDF", text)]


def init_db(pfad: str = DB_PFAD) -> sqlite3.Connection:
    """Wie Beispiel 01."""
    con = sqlite3.connect(pfad)
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    con.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            text TEXT NOT NULL,
            quelle TEXT NOT NULL,
            kapitel TEXT,
            position INTEGER
        )
    """)
    con.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            text, kapitel,
            content='chunks', content_rowid='id',
            tokenize='unicode61 remove_diacritics 1'
        )
    """)
    con.execute("""
        CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks
        BEGIN
            INSERT INTO chunks_fts(rowid, text, kapitel)
            VALUES (new.id, new.text, new.kapitel);
        END
    """)
    con.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_vec USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding FLOAT[1024]
        )
    """)
    con.commit()
    return con


def indexiere(con: sqlite3.Connection, ebook_verzeichnis: str) -> None:
    """Indexiert alle EPUBs und PDFs unter dem Verzeichnis."""
    pfade = (list(Path(ebook_verzeichnis).glob("**/*.epub"))
             + list(Path(ebook_verzeichnis).glob("**/*.pdf")))

    print(f"Gefunden: {len(pfade)} Datei(en)\n")

    for pfad in pfade:
        print(f"Verarbeite: {pfad.name}")

        # Text extrahieren mit Kapitelinfo
        try:
            if pfad.suffix.lower() == ".epub":
                kapitel_texte = extrahiere_epub_mit_kapiteln(str(pfad))
            else:
                kapitel_texte = extrahiere_pdf(str(pfad))
        except Exception as e:
            print(f"  Fehler beim Lesen: {e}")
            continue

        # Pro Kapitel chunken und einfügen
        for kapitel_titel, kapitel_text in kapitel_texte:
            chunks = chunke_rekursiv(kapitel_text, groesse=2000, ueberlapp=200)
            if not chunks:
                continue

            # Embeddings im Batch berechnen
            vektoren = EMB_MODELL.encode(
                chunks,
                normalize_embeddings=True,
                batch_size=16,
            )

            # In DB schreiben - durch den Trigger kommt FTS auch dazu
            for pos, (chunk, vek) in enumerate(zip(chunks, vektoren)):
                cur = con.execute(
                    "INSERT INTO chunks (text, quelle, kapitel, position) "
                    "VALUES (?, ?, ?, ?)",
                    (chunk, pfad.name, kapitel_titel, pos),
                )
                con.execute(
                    "INSERT INTO chunks_vec (chunk_id, embedding) "
                    "VALUES (?, ?)",
                    (cur.lastrowid, packe_vektor(vek.tolist())),
                )
        # Pro Datei einmal committen für Resilienz bei Abbruch
        con.commit()
        print(f"  -> indexiert.")

    print("\nIndexierung fertig.")


def main() -> None:
    import sys
    if len(sys.argv) != 2:
        print("Aufruf: python Beispiel_02_indexierung.py <ebook-verzeichnis>")
        sys.exit(1)

    con = init_db()
    indexiere(con, sys.argv[1])

    # Wie viele Chunks haben wir?
    anzahl = con.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    print(f"\nDatenbank enthält jetzt: {anzahl} Chunks")
    con.close()


if __name__ == "__main__":
    main()
