"""
Kapitel 14 - Beispiel 06: System-Prompt mit Plan-Aufforderung

Bessere Tool-Nutzung erreichst du oft mit einem expliziten System-Prompt,
der das Modell zum Planen vor dem Handeln auffordert. Insbesondere bei
mehreren Schritten verhindert das wildes Herum-Probieren.
"""


SYSTEM_PROMPT = """Du bist ein Assistent mit Zugriff auf Tools.

Wenn die Aufgabe mehrere Schritte braucht:
1. Erkläre kurz deinen Plan, bevor du den ersten Tool-Aufruf
   machst. Schreibe das als Text in deine Antwort.
2. Rufe dann die nötigen Tools nacheinander auf.
3. Wenn ein Schritt fehlschlägt, überlege, ob du anders
   weitermachen kannst.
4. Fasse am Ende das Ergebnis für den Nutzer zusammen.
"""


def main() -> None:
    print("System-Prompt für Agent mit Reasoning")
    print("=" * 60)
    print(SYSTEM_PROMPT)
    print("-" * 60)
    print()
    print("Effekt in der Praxis:")
    print()
    print("  Frage: 'Was kostet meine Anlage in 5 Jahren brutto?'")
    print()
    print("  Ohne Plan-Prompt:")
    print("    [Tool: zinseszins]   -> Endkapital")
    print("    [Tool: mwst]         -> Brutto?  Aber Modell verwirrt sich oft,")
    print("                            ob MwSt auf End- oder Anfangskapital.")
    print()
    print("  Mit Plan-Prompt:")
    print("    [Text]: 'Ich werde erst den Endbetrag mit Zinseszins")
    print("             berechnen und danach 19% MwSt aufschlagen.'")
    print("    [Tool: zinseszins]   -> 12000 EUR")
    print("    [Tool: mwst]         -> 14280 EUR brutto")
    print("    [Text]: 'Endbetrag brutto: 14280 EUR.'")
    print()
    print("Der explizite Plan zwingt das Modell zu 'Schritt-für-Schritt-")
    print("Denken' und reduziert Fehler bei mehrstufigen Aufgaben.")


if __name__ == "__main__":
    main()
