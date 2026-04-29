"""
Kapitel 6 - Beispiel 05: Vektor-Suche mit sqlite-vec

Komplettes Beispiel: Texte indexieren, eine Frage stellen, ähnlichste
Treffer zurückbekommen. Die k-nächste-Nachbarn-Suche läuft direkt in
SQL über die spezielle MATCH-Syntax.

Voraussetzung:
    pip install sqlite-vec sentence-transformers
"""
import sqlite3
import struct
import sqlite_vec
from sentence_transformers import SentenceTransformer


def packe(vektor) -> bytes:
    """Float-Vektor in Bytes für sqlite-vec."""
    return struct.pack(f"{len(vektor)}f", *vektor)


def main() -> None:
    print("Lade Modell...")
    modell = SentenceTransformer("BAAI/bge-m3")

    con = sqlite3.connect(":memory:")
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    # Tabelle anlegen
    con.execute("""
        CREATE VIRTUAL TABLE chunk_vektoren USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding FLOAT[1024]
        )
    """)

    # Wissensbasis aufbauen
    texte = [
        "Der Hund spielt im Garten",
        "Mein Hund jagt einen Ball",
        "Die Katze schläft auf dem Sofa",
        "Die Mehrwertsteuer beträgt 19 Prozent",
        "Der Eigenkapitalanteil ist eine wichtige Bilanzkennzahl",
    ]

    # Texte zur ID-Auflösung in Python merken
    texte_nach_id: dict[int, str] = {}

    # Embeddings erzeugen und speichern
    vektoren = modell.encode(texte, normalize_embeddings=True)
    for chunk_id, (text, vektor) in enumerate(zip(texte, vektoren), start=1):
        con.execute(
            "INSERT INTO chunk_vektoren (chunk_id, embedding) VALUES (?, ?)",
            (chunk_id, packe(vektor.tolist()))
        )
        texte_nach_id[chunk_id] = text
    con.commit()

    # Suchanfrage
    frage = "Was macht das Haustier?"
    print(f"\nSuchanfrage: {frage}")
    print("-" * 60)

    frage_vektor = modell.encode([frage], normalize_embeddings=True)[0]

    # k-nächste-Nachbarn-Suche
    # Die Syntax 'AND k = N' ist sqlite-vec-spezifisch und sagt:
    # "gib mir die N nächstgelegenen Vektoren"
    ergebnisse = con.execute("""
        SELECT chunk_id, distance
        FROM chunk_vektoren
        WHERE embedding MATCH ? AND k = 5
        ORDER BY distance
    """, (packe(frage_vektor.tolist()),)).fetchall()

    print("Treffer (sortiert nach Abstand, kleinerer Wert = ähnlicher):")
    for chunk_id, dist in ergebnisse:
        print(f"  Abstand {dist:.4f} | {texte_nach_id[chunk_id]}")

    con.close()


if __name__ == "__main__":
    main()
