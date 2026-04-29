"""
Kapitel 2 - Beispiel 02: Aufbau einer Chat-Konversation

Zeigt das übliche Format für Chat-Modelle: eine Liste von Nachrichten mit
Rollen (system, user, assistant). Dieses Format ist quasi Standard bei
OpenAI, Anthropic und lokalen Modellen.
"""


def main() -> None:
    # Eine Konversation besteht aus einer Liste von Nachrichten.
    # Die Reihenfolge ist wichtig - das Modell sieht sie chronologisch.
    messages = [
        {
            "role": "system",
            "content": "Du bist ein hilfreicher Assistent."
        },
        {
            "role": "user",
            "content": "Was ist die Hauptstadt von Frankreich?"
        },
        {
            "role": "assistant",
            "content": "Paris."
        },
        {
            "role": "user",
            "content": "Und die Einwohnerzahl?"
        },
    ]

    # Schöne Ausgabe der Konversation
    print("Konversation im Standard-Chat-Format:")
    print("=" * 60)
    for nachricht in messages:
        rolle = nachricht["role"].upper()
        inhalt = nachricht["content"]
        print(f"[{rolle}] {inhalt}")

    print()
    print(f"Gesamt: {len(messages)} Nachrichten")
    print()
    print("Was passiert beim Modell-Aufruf:")
    print("- System-Prompt definiert die Rolle (gilt für die ganze Session)")
    print("- User-Turns wechseln sich mit Assistant-Turns ab")
    print("- Die letzte Nachricht ist die aktuelle Frage,")
    print("  auf die das Modell jetzt antworten soll")


if __name__ == "__main__":
    main()
