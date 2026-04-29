"""
Kapitel 6 - Beispiel 01: SQLite FTS5 Volltextsuche

FTS5 ist eine SQLite-Erweiterung für Volltext-Suche mit BM25-Ranking.
unicode61 als Tokenizer behandelt deutsche Umlaute korrekt;
remove_diacritics 1 sorgt dafür, dass "Strasse" auch "Straße" findet.

Voraussetzung:
    Python-Standardbibliothek genügt - sqlite3 ist eingebaut.
    SQLite muss mit FTS5-Support kompiliert sein (üblich seit SQLite 3.9).
"""
import sqlite3


def main() -> None:
    # In-Memory-Datenbank, damit das Beispiel keine Datei hinterlässt
    con = sqlite3.connect(":memory:")
    cur = con.cursor()

    # FTS5-Tabelle anlegen
    # unicode61 ist der Standard-Tokenizer, für Deutsch geeignet
    cur.execute("""
        CREATE VIRTUAL TABLE chunks USING fts5(
            text,
            quelle,
            tokenize = "unicode61 remove_diacritics 1"
        )
    """)

    # Texte einfügen
    chunks = [
        ("Die Mehrwertsteuer in Deutschland beträgt 19 Prozent.", "steuer.txt"),
        ("Hunde sind treue Begleiter und brauchen Bewegung.", "haustiere.txt"),
        ("Die ermäßigte Mehrwertsteuer liegt bei 7 Prozent.", "steuer.txt"),
        ("Katzen sind selbständige Hausgenossen.", "haustiere.txt"),
    ]
    cur.executemany(
        "INSERT INTO chunks (text, quelle) VALUES (?, ?)",
        chunks
    )
    con.commit()

    # Einfache Suche
    print("Suche nach 'Mehrwertsteuer':")
    print("-" * 60)
    cur.execute(
        "SELECT text, quelle FROM chunks WHERE chunks MATCH ? ORDER BY rank",
        ("Mehrwertsteuer",)
    )
    for text, quelle in cur.fetchall():
        print(f"  [{quelle}] {text}")

    print()
    print("Beachte: 'Strasse' würde auch 'Straße' finden, weil")
    print("remove_diacritics aktiviert ist.")

    con.close()


if __name__ == "__main__":
    main()
