"""
Kapitel 11 - Beispiel 04: Vollständiger Tool-Use-Loop

Wenn das Modell mehrere Tools nacheinander aufrufen will (oder dasselbe
mehrfach), brauchen wir eine Schleife. Sie läuft, bis das Modell
stop_reason="end_turn" liefert oder wir ein Maximum erreichen.

Wichtig: Tool-Fehler werden zurückgegeben statt geschluckt - das Modell
kann dann selbst entscheiden, was es als nächstes tut.

Voraussetzung:
    pip install anthropic
    ANTHROPIC_API_KEY gesetzt
"""
import anthropic


tools = [
    {
        "name": "zinseszins_berechnen",
        "description": "Berechnet das Endkapital nach Zinseszins.",
        "input_schema": {
            "type": "object",
            "properties": {
                "kapital": {"type": "number"},
                "zinssatz_prozent": {"type": "number"},
                "jahre": {"type": "integer"},
            },
            "required": ["kapital", "zinssatz_prozent", "jahre"],
        },
    },
    {
        "name": "mwst_berechnen",
        "description": "Berechnet Brutto aus Netto und Mehrwertsteuersatz.",
        "input_schema": {
            "type": "object",
            "properties": {
                "netto": {"type": "number"},
                "mwst_prozent": {"type": "number"},
            },
            "required": ["netto", "mwst_prozent"],
        },
    },
]


def zinseszins_berechnen(kapital, zinssatz_prozent, jahre):
    faktor = (1 + zinssatz_prozent / 100) ** jahre
    return round(kapital * faktor, 2)


def mwst_berechnen(netto, mwst_prozent):
    return round(netto * (1 + mwst_prozent / 100), 2)


funktionen = {
    "zinseszins_berechnen": zinseszins_berechnen,
    "mwst_berechnen": mwst_berechnen,
}


def chat_mit_tools(client: anthropic.Anthropic, frage: str,
                   max_runden: int = 10) -> str:
    """Komplette Schleife: führt so viele Tool-Aufrufe aus, wie nötig."""
    nachrichten = [{"role": "user", "content": frage}]

    for runde in range(max_runden):
        print(f"  [Runde {runde + 1}] Sende Anfrage...")
        antwort = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            tools=tools,
            messages=nachrichten,
        )

        # Antwort zur Konversation hinzufügen
        nachrichten.append({"role": "assistant", "content": antwort.content})

        # Wenn keine Tools mehr, sind wir fertig
        if antwort.stop_reason != "tool_use":
            for block in antwort.content:
                if block.type == "text":
                    return block.text
            return ""

        # Alle Tool-Aufrufe der Runde sammeln und ausführen
        tool_results = []
        for block in antwort.content:
            if block.type == "tool_use":
                print(f"    -> {block.name}({block.input})")
                try:
                    ergebnis = funktionen[block.name](**block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(ergebnis),
                    })
                except Exception as e:
                    # Fehler ans Modell zurückgeben, nicht abbrechen
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": f"Fehler: {e}",
                        "is_error": True,
                    })

        nachrichten.append({"role": "user", "content": tool_results})

    return "Maximale Tool-Runden erreicht."


def main() -> None:
    client = anthropic.Anthropic()

    frage = (
        "Ich plane folgendes: 10000 Euro netto Anlage, "
        "darauf zahle ich 19% Mehrwertsteuer. "
        "Den Bruttobetrag lege ich für 5 Jahre zu 3,5% Zinsen an. "
        "Wie viel habe ich am Ende?"
    )

    print(f"Frage: {frage}\n")
    print("Tool-Loop läuft...")
    antwort = chat_mit_tools(client, frage)

    print()
    print("Endgültige Antwort:")
    print("-" * 60)
    print(antwort)


if __name__ == "__main__":
    main()
