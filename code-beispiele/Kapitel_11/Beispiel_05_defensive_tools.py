"""
Kapitel 11 - Beispiel 05: Defensive Programmierung am Tool-Rand

Modelle liefern manchmal kaputte Argumente: falsche Typen, negative
Beträge, unrealistische Werte. Die Tool-Funktion muss validieren und
gute Fehlermeldungen werfen, damit das Modell den Fehler verstehen und
korrigieren kann.

Strukturierte Outputs (dict) sind besser als einzelne Zahlen, weil das
LLM den Kontext sofort versteht.
"""


def zinseszins_berechnen(kapital, zinssatz_prozent, jahre):
    """Robuste Variante: validiert Eingaben und liefert strukturierten Output.

    Args:
        kapital: Anfangskapital in EUR (akzeptiert auch String, der zu Zahl wird)
        zinssatz_prozent: Jahreszinssatz in Prozent
        jahre: Laufzeit in vollen Jahren

    Returns:
        dict mit endkapital, zinsen_gesamt, waehrung
    """
    # 1. Typen prüfen und konvertieren
    try:
        kapital = float(kapital)
        zinssatz_prozent = float(zinssatz_prozent)
        jahre = int(jahre)
    except (TypeError, ValueError):
        raise ValueError(
            "Argumente müssen Zahlen sein. "
            "kapital (float), zinssatz_prozent (float), jahre (int)."
        )

    # 2. Werte-Bereiche prüfen
    if kapital < 0:
        raise ValueError("Kapital darf nicht negativ sein.")
    if zinssatz_prozent < -100:
        raise ValueError("Zinssatz unter -100% ergibt keinen Sinn.")
    if jahre < 0:
        raise ValueError("Anzahl Jahre darf nicht negativ sein.")
    if jahre > 1000:
        raise ValueError("Anzahl Jahre unrealistisch groß.")

    # 3. Eigentliche Berechnung
    faktor = (1 + zinssatz_prozent / 100) ** jahre

    # 4. Strukturierter Output mit Einheit
    return {
        "endkapital": round(kapital * faktor, 2),
        "zinsen_gesamt": round(kapital * (faktor - 1), 2),
        "waehrung": "EUR",
    }


def main() -> None:
    print("Test-Aufrufe der defensiven Implementierung")
    print("=" * 60)

    # Normaler Fall
    print("\n1. Normaler Aufruf (5000 EUR, 4%, 10 Jahre):")
    print(f"   {zinseszins_berechnen(5000, 4, 10)}")

    # String statt Zahl - wird konvertiert
    print("\n2. String als Eingabe ('5000', '4', '10'):")
    print(f"   {zinseszins_berechnen('5000', '4', '10')}")

    # Negatives Kapital - Fehler
    print("\n3. Negatives Kapital (sollte Fehler werfen):")
    try:
        zinseszins_berechnen(-1000, 4, 10)
    except ValueError as e:
        print(f"   Fehler: {e}")

    # Unrealistische Laufzeit - Fehler
    print("\n4. Unrealistische Laufzeit (5000 Jahre):")
    try:
        zinseszins_berechnen(1000, 4, 5000)
    except ValueError as e:
        print(f"   Fehler: {e}")

    # Kein Numerisches Argument - Fehler
    print("\n5. Kein konvertierbares Argument ('viel'):")
    try:
        zinseszins_berechnen("viel", 4, 10)
    except ValueError as e:
        print(f"   Fehler: {e}")

    print()
    print("Alle Fehlermeldungen sind aussagekräftig - das Modell kann")
    print("daraus erschließen, was es korrigieren muss, und ggf. nachfragen.")


if __name__ == "__main__":
    main()
