"""
Kapitel 11 - Beispiel 02: Erste Anfrage mit Function Calling

Der erste Aufruf an das LLM mit Tools. Das Modell entscheidet, ob es
das Tool aufrufen will. Wenn ja, ist die stop_reason 'tool_use' und
die Antwort enthält tool_use-Blöcke statt Text.

Voraussetzung:
    pip install anthropic
    Umgebungsvariable ANTHROPIC_API_KEY gesetzt
"""
import anthropic


# Tool-Definition (siehe Beispiel 01)
tools = [
    {
        "name": "zinseszins_berechnen",
        "description": (
            "Berechnet das Endkapital nach Zinseszins für ein "
            "gegebenes Anfangskapital, einen Zinssatz und eine "
            "Anzahl Jahre."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "kapital": {"type": "number"},
                "zinssatz_prozent": {"type": "number"},
                "jahre": {"type": "integer"},
            },
            "required": ["kapital", "zinssatz_prozent", "jahre"],
        },
    }
]


def zinseszins_berechnen(kapital: float, zinssatz_prozent: float,
                         jahre: int) -> float:
    """Die echte Implementierung der Funktion."""
    faktor = (1 + zinssatz_prozent / 100) ** jahre
    return round(kapital * faktor, 2)


# Mapping vom Tool-Namen zur Python-Funktion
funktionen = {
    "zinseszins_berechnen": zinseszins_berechnen,
}


def main() -> None:
    client = anthropic.Anthropic()

    nachrichten = [
        {
            "role": "user",
            "content": (
                "Wenn ich heute 5000 Euro zu 4% Zinsen anlege, "
                "wie viel habe ich nach 10 Jahren?"
            ),
        }
    ]

    print("Sende Frage ans Modell mit Tool-Definitionen...")
    antwort = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        tools=tools,
        messages=nachrichten,
    )

    print(f"stop_reason: {antwort.stop_reason}")
    print()

    # Bei tool_use enthält die Antwort einen Tool-Aufruf-Block
    if antwort.stop_reason == "tool_use":
        print("Das Modell möchte ein Tool aufrufen:")
        for block in antwort.content:
            if block.type == "tool_use":
                print(f"  Tool: {block.name}")
                print(f"  Argumente: {block.input}")
                print(f"  ID: {block.id}")
    else:
        print("Das Modell hat direkt geantwortet (ohne Tool-Aufruf):")
        for block in antwort.content:
            if block.type == "text":
                print(block.text)


if __name__ == "__main__":
    main()
