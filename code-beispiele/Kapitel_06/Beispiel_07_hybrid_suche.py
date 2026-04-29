"""
Kapitel 6 - Beispiel 07: Komplette Hybrid-Suche

Volltext-Suche (BM25) und Vektor-Suche werden parallel gefahren und mit
RRF zusammengeführt. Das ist der Stand der Technik für RAG-Systeme.

Voraussetzung:
    pip install sqlite-vec sentence-transformers
"""
import sqlite3
import struct
import sqlite_vec
from sentence_transformers import SentenceTransformer


def packe(vektor) -> bytes:
    return struct.pack(f"{len(vektor)}f", *vektor)


def rrf_kombinieren(listen: list[list[int]], k: int = 60) -> dict[int, float]:
    """Reciprocal Rank Fusion: mehrere Listen zu einer kombinierten Liste."""
    scores: dict[int, float] = {}
    for liste in listen:
        for rang, doc_id in enumerate(liste, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1 / (k + rang)
    return scores


def baue_index(con: sqlite3.Connection, modell, texte: list[str]) -> None:
    """Legt FTS5- und Vektor-Tabelle an und befüllt beide."""
    # FTS5 für Volltext
    con.execute("""
        CREATE VIRTUAL TABLE chunks USING fts5(
            text,
            tokenize = "unicode61 remove_diacritics 1"
        )
    """)
    # Vektor-Tabelle
    con.execute("""
        CREATE VIRTUAL TABLE chunk_vektoren USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding FLOAT[1024]
        )
    """)

    vektoren = modell.encode(texte, normalize_embeddings=True)
    for chunk_id, (text, vektor) in enumerate(zip(texte, vektoren), start=1):
        # In FTS5 erzwingt rowid die Synchronisation der IDs
        con.execute("INSERT INTO chunks (rowid, text) VALUES (?, ?)",
                    (chunk_id, text))
        con.execute(
            "INSERT INTO chunk_vektoren (chunk_id, embedding) VALUES (?, ?)",
            (chunk_id, packe(vektor.tolist()))
        )
    con.commit()


def hybrid_suche(con: sqlite3.Connection, modell, frage: str,
                 top_k: int = 10) -> list[tuple[int, float]]:
    """Macht beide Suchen und führt sie mit RRF zusammen."""

    # 1. BM25-Suche, breit (30 Kandidaten)
    bm25 = con.execute("""
        SELECT rowid FROM chunks
        WHERE chunks MATCH ?
        ORDER BY rank
        LIMIT 30
    """, (frage,)).fetchall()
    bm25_ids = [r[0] for r in bm25]

    # 2. Vektor-Suche, ebenfalls 30 Kandidaten
    frage_vektor = modell.encode([frage], normalize_embeddings=True)[0]
    vek = con.execute("""
        SELECT chunk_id FROM chunk_vektoren
        WHERE embedding MATCH ? AND k = 30
        ORDER BY distance
    """, (packe(frage_vektor.tolist()),)).fetchall()
    vek_ids = [r[0] for r in vek]

    # 3. Mit RRF zusammenführen
    scores = rrf_kombinieren([bm25_ids, vek_ids])

    # 4. Top-K zurückgeben
    return sorted(scores.items(), key=lambda x: -x[1])[:top_k]


def main() -> None:
    print("Lade Modell...")
    modell = SentenceTransformer("BAAI/bge-m3")

    con = sqlite3.connect(":memory:")
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    texte = [
        "Die Mehrwertsteuer in Deutschland beträgt 19 Prozent.",
        "Hunde sind treue Begleiter und brauchen täglich Bewegung.",
        "Mein Hund jagt einen Ball im Garten.",
        "Die ermäßigte Mehrwertsteuer liegt bei 7 Prozent.",
        "Katzen sind selbständige Hausgenossen.",
        "Der Eigenkapitalanteil ist eine zentrale Bilanzkennzahl.",
    ]

    print("Baue Index auf...")
    baue_index(con, modell, texte)

    frage = "Was macht das Haustier?"
    print(f"\nFrage: {frage}\n")

    treffer = hybrid_suche(con, modell, frage, top_k=5)

    print("Hybrid-Treffer (RRF-Score, Text):")
    print("-" * 60)
    for chunk_id, score in treffer:
        text = con.execute(
            "SELECT text FROM chunks WHERE rowid = ?", (chunk_id,)
        ).fetchone()[0]
        print(f"  {score:.4f} | {text}")

    con.close()


if __name__ == "__main__":
    main()
