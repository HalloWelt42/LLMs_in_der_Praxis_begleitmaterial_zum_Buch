"""
Kapitel 6 - Beispiel 02: FTS5 mit BM25-Ranking-Werten

FTS5 berechnet bei MATCH automatisch einen BM25-Score und legt ihn in
der speziellen Spalte 'rank' ab. Niedrigere Werte sind bessere Treffer
(SQLite gibt den negativen Score zurück).
"""
import sqlite3


def main() -> None:
    con = sqlite3.connect(":memory:")
    cur = con.cursor()

    cur.execute("""
        CREATE VIRTUAL TABLE chunks USING fts5(
            text,
            quelle,
            tokenize = "unicode61 remove_diacritics 1"
        )
    """)

    # Einige Testdaten mit unterschiedlich starker Übereinstimmung
    chunks = [
        ("Die Mehrwertsteuer in Deutschland beträgt 19 Prozent.", "a.txt"),
        ("Mehrwertsteuer und Umsatzsteuer sind dasselbe.", "b.txt"),
        ("Prozent ist eine Verhältnisangabe.", "c.txt"),
        ("Die ermäßigte Mehrwertsteuer liegt bei 7 Prozent.", "d.txt"),
    ]
    cur.executemany(
        "INSERT INTO chunks (text, quelle) VALUES (?, ?)",
        chunks
    )

    # Mehrere Begriffe -> bessere Treffer haben mehr davon
    print("Suche nach 'Mehrwertsteuer Prozent' (UND-verknüpft):")
    print("-" * 60)
    cur.execute("""
        SELECT text, rank
        FROM chunks
        WHERE chunks MATCH ?
        ORDER BY rank
    """, ("Mehrwertsteuer Prozent",))

    for text, rang in cur.fetchall():
        # Score ist negativ, je kleiner desto besser - wir drehen für die Anzeige
        print(f"  Score {-rang:.3f} | {text}")

    print()
    print("Beobachtung: Texte mit beiden Wörtern landen oben.")
    print("Der BM25-Score belohnt seltenere Begriffe stärker als häufige.")

    con.close()


if __name__ == "__main__":
    main()
