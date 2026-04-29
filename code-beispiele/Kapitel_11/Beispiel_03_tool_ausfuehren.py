"""
Kapitel 11 - Beispiel 03: Tool ausführen und Ergebnis zurückgeben

Der zweistufige Loop: Modell sagt was es will, wir führen es aus,
schicken das Ergebnis zurück, das Modell formuliert die finale Antwort.

Voraussetzung:
    pip install anthropic
    ANTHROPIC_API_KEY gesetzt
"""
import anthropic


tools = [
    {
        "name": "zinseszins_berechnen",
        "description": (
            "Berechnet das Endkapital nach Zinseszins."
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


def zinseszins_berechnen(kapital, zinssatz_prozent, jahre):
    faktor = (1 + zinssatz_prozent / 100) ** jahre
    return round(kapital * faktor, 2)


funktionen = {"zinseszins_berechnen": zinseszins_berechnen}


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

    # Erste Runde: Modell entscheidet, ein Tool aufzurufen
    print("Runde 1: Frage ans Modell stellen...")
    antwort = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        tools=tools,
        messages=nachrichten,
    )

    # Den Tool-Aufruf finden und ausführen
    tool_use_id = None
    ergebnis = None
    for block in antwort.content:
        if block.type == "tool_use":
            print(f"  Modell will aufrufen: {block.name}({block.input})")
            ergebnis = funktionen[block.name](**block.input)
            tool_use_id = block.id
            print(f"  Ergebnis: {ergebnis}")

    if tool_use_id is None:
        print("Modell hat ohne Tool-Aufruf geantwortet.")
        return

    # Modell-Antwort und Tool-Ergebnis an die Konversation anhängen
    nachrichten.append({"role": "assistant", "content": antwort.content})
    nachrichten.append({
        "role": "user",
        "content": [{
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": str(ergebnis),
        }]
    })

    # Zweite Runde: Modell formuliert die endgültige Antwort
    print("\nRunde 2: Tool-Ergebnis zurück ans Modell, finale Antwort holen...")
    finale = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        tools=tools,
        messages=nachrichten,
    )

    print()
    print("Endgültige Antwort:")
    print("-" * 60)
    for block in finale.content:
        if block.type == "text":
            print(block.text)


if __name__ == "__main__":
    main()
