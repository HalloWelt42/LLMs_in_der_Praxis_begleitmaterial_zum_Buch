"""
Kapitel 6 - Beispiel 03: sqlite-vec laden

sqlite-vec ist eine Erweiterung, die SQLite zu einer Vektor-Datenbank macht.
Klein, schnell, schreibt in dieselbe Datei wie der Rest der Daten.

Voraussetzung:
    pip install sqlite-vec
"""
import sqlite3
import sqlite_vec


def main() -> None:
    con = sqlite3.connect(":memory:")

    # Erweiterungen laden ist standardmäßig deaktiviert -> aktivieren
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    # Versionsabfrage als Funktionstest
    version = con.execute("SELECT vec_version()").fetchone()
    print(f"sqlite-vec geladen, Version: {version[0]}")
    print()
    print("Damit können wir jetzt VIRTUAL TABLEs vom Typ 'vec0' anlegen,")
    print("die hochdimensionale Vektoren speichern und schnell durchsuchen.")

    con.close()


if __name__ == "__main__":
    main()
