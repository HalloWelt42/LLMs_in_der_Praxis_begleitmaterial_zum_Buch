"""
Kapitel 15 - Beispiel 03: RAG-Modul

Die komplette Such-Pipeline:
  1. Hybrid-Suche (FTS5 + Vektor)
  2. RRF zur Konsensbildung
  3. Volltexte holen
  4. Re-Ranking mit Cross-Encoder
  5. Top-N als strukturierte Treffer zurückgeben

Voraussetzung:
    pip install sqlite-vec sentence-transformers
    Indexierte Datenbank aus Beispiel 02.
"""
import sqlite3
import struct

import sqlite_vec
from sentence_transformers import SentenceTransformer, CrossEncoder


DB_PFAD = "wissen.db"

# Modelle global laden, damit sie wiederverwendet werden
EMB_MODELL = SentenceTransformer("BAAI/bge-m3")
RERANK_MODELL = CrossEncoder("BAAI/bge-reranker-v2-m3")


def packe_vektor(vek) -> bytes:
    return struct.pack(f"{len(vek)}f", *vek)


def hybrid_treffer(con: sqlite3.Connection, frage: str,
                   k: int = 30) -> list[tuple[int, float]]:
    """Holt Kandidaten aus FTS5 und Vektor-Index, kombiniert mit RRF."""

    # FTS5: aus der Frage eine OR-Anfrage bauen, kurze Wörter raus
    versuch_anfrage = " OR ".join(
        wort for wort in frage.split() if len(wort) > 2
    )
    if not versuch_anfrage:
        versuch_anfrage = frage

    # FTS5-Suche, robust gegen ungültige Syntax
    bm25_ids: list[int] = []
    try:
        bm25_ids = [r[0] for r in con.execute(
            "SELECT rowid FROM chunks_fts WHERE chunks_fts MATCH ? "
            "ORDER BY rank LIMIT ?",
            (versuch_anfrage, k)
        ).fetchall()]
    except sqlite3.OperationalError:
        # FTS5-Syntax-Fehler bei seltsamen Anfragen - einfach leer lassen
        pass

    # Vektor-Suche
    frage_vek = EMB_MODELL.encode([frage], normalize_embeddings=True)[0]
    vek_ids = [r[0] for r in con.execute(
        "SELECT chunk_id FROM chunks_vec "
        "WHERE embedding MATCH ? AND k = ? "
        "ORDER BY distance",
        (packe_vektor(frage_vek.tolist()), k)
    ).fetchall()]

    # RRF-Fusion
    scores: dict[int, float] = {}
    for liste in (bm25_ids, vek_ids):
        for rang, cid in enumerate(liste, start=1):
            scores[cid] = scores.get(cid, 0.0) + 1 / (60 + rang)

    return sorted(scores.items(), key=lambda x: -x[1])


def hole_kontext(con: sqlite3.Connection, frage: str,
                 n_final: int = 5) -> list[dict]:
    """Volle RAG-Pipeline mit Re-Ranking."""

    # 1. Hybrid-Treffer (~30 Kandidaten)
    kandidaten = hybrid_treffer(con, frage, k=30)
    if not kandidaten:
        return []

    # 2. Volltexte aus den IDs holen
    chunk_ids = [c[0] for c in kandidaten]
    platzhalter = ",".join("?" * len(chunk_ids))
    rohdaten = con.execute(
        f"SELECT id, text, quelle, kapitel FROM chunks "
        f"WHERE id IN ({platzhalter})",
        chunk_ids
    ).fetchall()
    nach_id = {r[0]: r for r in rohdaten}

    # 3. Re-Ranking
    paare = [(frage, nach_id[cid][1]) for cid in chunk_ids if cid in nach_id]
    rerank_scores = RERANK_MODELL.predict(paare)

    # 4. Sortieren und Top-N nehmen
    indices = sorted(
        range(len(rerank_scores)),
        key=lambda i: -rerank_scores[i],
    )[:n_final]

    ergebnis = []
    for i in indices:
        cid = chunk_ids[i]
        if cid in nach_id:
            _, text, quelle, kapitel = nach_id[cid]
            ergebnis.append({
                "text": text,
                "quelle": quelle,
                "kapitel": kapitel,
                "score": float(rerank_scores[i]),
            })
    return ergebnis


def main() -> None:
    import sys
    if len(sys.argv) < 2:
        print("Aufruf: python Beispiel_03_rag_modul.py 'Deine Frage'")
        sys.exit(1)

    frage = " ".join(sys.argv[1:])

    con = sqlite3.connect(DB_PFAD)
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    print(f"Frage: {frage}\n")

    treffer = hole_kontext(con, frage, n_final=5)

    if not treffer:
        print("Keine Treffer gefunden.")
        return

    print(f"Top-{len(treffer)}-Treffer (nach Re-Ranking):")
    print("=" * 70)
    for i, t in enumerate(treffer, 1):
        print(f"\n[{i}] Score {t['score']:.3f} | {t['quelle']} / {t['kapitel']}")
        print(f"    {t['text'][:200]}...")

    con.close()


if __name__ == "__main__":
    main()
