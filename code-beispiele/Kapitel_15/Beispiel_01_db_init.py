"""
Kapitel 15 - Beispiel 01: Datenbank-Initialisierung des Wissensagenten

Drei Tabellen in einer SQLite-Datei:
  - chunks: die rohen Textstücke (Daten)
  - chunks_fts: FTS5-Index für Volltext-Suche (Synchronisierung über Trigger)
  - chunks_vec: Vektor-Index für semantische Suche

Trigger sorgen dafür, dass FTS5 automatisch aktuell bleibt, wenn neue
Chunks in die Haupttabelle geschrieben werden.

Voraussetzung:
    pip install sqlite-vec
"""
import sqlite3
import sqlite_vec


DB_PFAD = "wissen.db"


def init_db(pfad: str = DB_PFAD) -> sqlite3.Connection:
    """Legt alle Tabellen an, falls noch nicht vorhanden."""
    con = sqlite3.connect(pfad)
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    # Haupttabelle für Chunks (mit Metadaten)
    con.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            text TEXT NOT NULL,
            quelle TEXT NOT NULL,
            kapitel TEXT,
            position INTEGER
        )
    """)

    # FTS5-Index über Text und Kapitel
    # content='chunks' verknüpft den FTS-Index mit der Haupttabelle,
    # content_rowid='id' sagt: nutze die id-Spalte als rowid
    con.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            text, kapitel,
            content='chunks', content_rowid='id',
            tokenize='unicode61 remove_diacritics 1'
        )
    """)

    # Trigger, damit FTS5 sich automatisch aktualisiert
    # bei jedem INSERT in chunks
    con.execute("""
        CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks
        BEGIN
            INSERT INTO chunks_fts(rowid, text, kapitel)
            VALUES (new.id, new.text, new.kapitel);
        END
    """)

    # Vektor-Tabelle (1024-dim für BGE-M3)
    con.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_vec USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding FLOAT[1024]
        )
    """)
    con.commit()
    return con


def main() -> None:
    print(f"Initialisiere Datenbank: {DB_PFAD}")
    con = init_db()

    # Prüfen, dass alle Tabellen da sind
    tabellen = con.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type IN ('table', 'trigger') AND name NOT LIKE 'sqlite_%'"
    ).fetchall()

    print(f"\nAngelegte Tabellen und Trigger ({len(tabellen)}):")
    for (name,) in tabellen:
        print(f"  - {name}")

    print()
    print("Schema im Überblick:")
    print("  chunks       Haupttabelle (Text + Metadaten)")
    print("  chunks_fts   Volltext-Index (auto-sync via Trigger)")
    print("  chunks_vec   Vektor-Index für semantische Suche")
    print("  chunks_ai    Trigger, der chunks -> chunks_fts spiegelt")

    con.close()


if __name__ == "__main__":
    main()
