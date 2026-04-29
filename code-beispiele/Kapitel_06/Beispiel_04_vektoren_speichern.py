"""
Kapitel 6 - Beispiel 04: Vektoren mit sqlite-vec speichern

Wir legen eine Tabelle für 1024-dimensionale Vektoren an (passend zu BGE-M3)
und füllen sie mit echten Embeddings.

Voraussetzung:
    pip install sqlite-vec sentence-transformers
"""
import sqlite3
import struct
import sqlite_vec
from sentence_transformers import SentenceTransformer


def packe(vektor) -> bytes:
    """Wandelt einen Float-Vektor in das von sqlite-vec erwartete Byte-Format um.

    Es ist einfach das Standard-Float-Format (4 Byte je Wert), eng aneinander.
    """
    return struct.pack(f"{len(vektor)}f", *vektor)


def main() -> None:
    print("Lade Embedding-Modell...")
    modell = SentenceTransformer("BAAI/bge-m3")

    print("Initialisiere SQLite mit sqlite-vec...")
    con = sqlite3.connect(":memory:")
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    # Tabelle für 1024-dimensionale Vektoren
    con.execute("""
        CREATE VIRTUAL TABLE chunk_vektoren USING vec0(
            chunk_id INTEGER PRIMARY KEY,
            embedding FLOAT[1024]
        )
    """)

    # Beispieltexte
    texte = [
        "Der Hund spielt im Garten",
        "Die Katze schläft auf dem Sofa",
        "Die Mehrwertsteuer beträgt 19 Prozent",
    ]

    print(f"Erzeuge Embeddings für {len(texte)} Texte...")
    vektoren = modell.encode(texte, normalize_embeddings=True)

    # In die Vektor-Tabelle einfügen
    for chunk_id, vektor in enumerate(vektoren, start=1):
        con.execute(
            "INSERT INTO chunk_vektoren (chunk_id, embedding) VALUES (?, ?)",
            (chunk_id, packe(vektor.tolist()))
        )
    con.commit()

    # Prüfen, dass die Daten drin sind
    anzahl = con.execute(
        "SELECT COUNT(*) FROM chunk_vektoren"
    ).fetchone()[0]
    print(f"In der Vektor-Tabelle: {anzahl} Einträge")

    con.close()


if __name__ == "__main__":
    main()
