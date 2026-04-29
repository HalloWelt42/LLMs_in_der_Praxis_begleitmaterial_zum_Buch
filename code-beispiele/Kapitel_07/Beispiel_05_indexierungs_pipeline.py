"""
Kapitel 7 - Beispiel 05: Indexierungs-Pipeline für eine Ebook-Sammlung

Geht ein Verzeichnis durch, extrahiert Text aus EPUBs und PDFs, chunked
und legt alles in einer SQLite-Datenbank ab. Der praktische Aufhänger
für deinen persönlichen Wissensagenten.

Voraussetzung:
    pip install ebooklib beautifulsoup4 pypdf sentence-transformers \\
                sqlite-vec
"""
import sqlite3
import struct
from pathlib import Path

import sqlite_vec
from sentence_transformers import SentenceTransformer
from ebooklib import epub
from bs4 import BeautifulSoup


ITEM_DOCUMENT = 9


# ----- Hilfsfunktionen -----

def packe(vektor) -> bytes:
    """Float-Vektor in Bytes für sqlite-vec."""
    return struct.pack(f"{len(vektor)}f", *vektor)


def extrahiere_epub(pfad: str) -> str:
    buch = epub.read_epub(pfad)
    kapitel = []
    for item in buch.get_items_of_type(ITEM_DOCUMENT):
        suppe = BeautifulSoup(item.get_content(), "html.parser")
        text = "\n\n".join(
            tag.get_text(strip=True)
            for tag in suppe.find_all(["h1", "h2", "h3", "p"])
        )
        if text.strip():
            kapitel.append(text)
    return "\n\n".join(kapitel)


def extrahiere_pdf(pfad: str) -> str:
    """Einfache PDF-Extraktion. Komplexe Layouts brauchen besseres Tooling."""
    from pypdf import PdfReader
    reader = PdfReader(pfad)
    return "\n\n".join(seite.extract_text() or "" for seite in reader.pages)


def chunke_rekursiv(text: str, groesse: int = 2000,
                    ueberlapp: int = 200) -> list[str]:
    """Rekursive Zerlegung an Absätzen, Sätzen, Wörtern."""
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


# ----- Datenbank-Setup -----

def initialisiere_db(pfad: str) -> sqlite3.Connection:
    """Legt Tabellen für FTS5 und Vektoren an."""
    con = sqlite3.connect(pfad)
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    con.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(
            text, quelle,
            tokenize = "unicode61 remove_diacritics 1"
        )
    """)
    con.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunk_vektoren USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding FLOAT[1024]
        )
    """)
    return con


def speichere_chunk(con: sqlite3.Connection, text: str, quelle: str,
                    vektor) -> None:
    """Schreibt einen Chunk in beide Tabellen mit synchronisierter ID."""
    cur = con.execute(
        "INSERT INTO chunks (text, quelle) VALUES (?, ?)",
        (text, quelle)
    )
    chunk_id = cur.lastrowid
    con.execute(
        "INSERT INTO chunk_vektoren (chunk_id, embedding) VALUES (?, ?)",
        (chunk_id, packe(vektor.tolist()))
    )


# ----- Hauptpipeline -----

def indexiere_ebook_sammlung(verzeichnis: str, db_pfad: str) -> None:
    """Indexiert alle EPUBs und PDFs in einem Verzeichnis."""
    print("Lade Modell...")
    modell = SentenceTransformer("BAAI/bge-m3")

    print(f"Initialisiere Datenbank {db_pfad}...")
    con = initialisiere_db(db_pfad)

    # EPUBs und PDFs sammeln
    pfade = list(Path(verzeichnis).glob("**/*.epub"))
    pfade += list(Path(verzeichnis).glob("**/*.pdf"))

    print(f"Gefunden: {len(pfade)} Datei(en)\n")

    for pfad in pfade:
        print(f"Verarbeite: {pfad.name}")

        # 1. Text extrahieren
        try:
            if pfad.suffix.lower() == ".epub":
                text = extrahiere_epub(str(pfad))
            else:
                text = extrahiere_pdf(str(pfad))
        except Exception as e:
            print(f"  Fehler beim Lesen: {e}")
            continue

        # 2. Chunken (Faustregel: 2000 Zeichen ~ 500 Tokens)
        chunks = chunke_rekursiv(text, groesse=2000, ueberlapp=200)
        print(f"  -> {len(chunks)} Chunks")

        # 3. Embeddings in Batches
        vektoren = modell.encode(
            chunks,
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=False,
        )

        # 4. Speichern
        for chunk_text, vektor in zip(chunks, vektoren):
            speichere_chunk(con, chunk_text, pfad.name, vektor)

        con.commit()
        print(f"  -> gespeichert.\n")

    con.close()
    print("Fertig.")


def main() -> None:
    import sys
    if len(sys.argv) != 3:
        print("Aufruf:")
        print("  python Beispiel_05_indexierungs_pipeline.py "
              "<verzeichnis> <db-pfad>")
        print()
        print("Beispiel:")
        print("  python Beispiel_05_indexierungs_pipeline.py "
              "~/ebooks wissen.db")
        sys.exit(1)

    indexiere_ebook_sammlung(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
