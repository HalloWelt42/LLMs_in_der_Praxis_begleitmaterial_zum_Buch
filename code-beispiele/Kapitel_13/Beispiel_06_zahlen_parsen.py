"""
Kapitel 13 - Beispiel 06: Robustes Zahlen-Parsen für Tool-Inputs

LLMs liefern Zahlen mal als Float, mal als String, mal mit deutscher
Notation ("1.234,56 €"), mal mit englischer ("1,234.56"). Eine kleine
Hilfsfunktion macht das Tool robust gegen all diese Varianten.

Diese Funktion baust du in deine Tool-Implementierungen ein.
"""


def parse_zahl(wert) -> float:
    """Toleriert deutsche und englische Zahlformate.

    Akzeptiert:
        - Echte Zahlen (int, float)
        - "1234.56"          - Englisch
        - "1234,56"          - Deutsch
        - "1.234,56 €"       - Deutsch mit Tausender-Trenner und Währung
        - "1,234.56 USD"     - Englisch mit Tausender und Währung
        - "  100 EUR  "      - Mit Whitespace und Währung

    Wirft ValueError, wenn die Konvertierung scheitert.
    """
    if isinstance(wert, (int, float)):
        return float(wert)

    if isinstance(wert, str):
        # Whitespace und Währungen entfernen
        bereinigt = wert.strip()
        for symbol in ("EUR", "€", "USD", "$", "GBP", "£", "CHF"):
            bereinigt = bereinigt.replace(symbol, "")
        # Auch geschützte und Standard-Leerzeichen raus
        bereinigt = bereinigt.replace(" ", "").replace("\u00a0", "")

        # Heuristik fürs Dezimaltrenner-Format
        if "," in bereinigt and "." in bereinigt:
            # Beide drin: Punkt = Tausender, Komma = Dezimal (deutsch)
            bereinigt = bereinigt.replace(".", "").replace(",", ".")
        elif "," in bereinigt:
            # Nur Komma: Dezimaltrenner (deutsch)
            bereinigt = bereinigt.replace(",", ".")
        # Nur Punkt: schon richtig (englisch)

        return float(bereinigt)

    raise ValueError(f"Kann '{wert}' nicht in Zahl wandeln.")


def main() -> None:
    print("Test der parse_zahl-Funktion")
    print("=" * 60)

    testfaelle = [
        # (Eingabe, Erwartung)
        (1234.56, 1234.56),
        ("1234.56", 1234.56),
        ("1234,56", 1234.56),
        ("1.234,56", 1234.56),
        ("1.234,56 €", 1234.56),
        ("1,234.56 USD", 1234.56),
        ("  100 EUR  ", 100.0),
        ("19", 19.0),
        ("0,07", 0.07),
        ("1\u00a0234,56", 1234.56),  # Geschütztes Leerzeichen als Tausendertrenner
    ]

    for eingabe, erwartet in testfaelle:
        ergebnis = parse_zahl(eingabe)
        ok = "✓" if abs(ergebnis - erwartet) < 0.01 else "✗"
        print(f"  {ok}  {eingabe!r:<25} -> {ergebnis} "
              f"(erwartet: {erwartet})")

    print()
    print("Fehlerfälle:")
    for eingabe in (None, [], {}, "kein numerischer Wert"):
        try:
            parse_zahl(eingabe)
            print(f"  ?  {eingabe!r}: kein Fehler geworfen")
        except (ValueError, TypeError) as e:
            print(f"  ✓  {eingabe!r}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
