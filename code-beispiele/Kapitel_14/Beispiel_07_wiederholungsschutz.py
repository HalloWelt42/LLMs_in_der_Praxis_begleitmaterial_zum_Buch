"""
Kapitel 14 - Beispiel 07: Tool-Loop mit Wiederholungs-Schutz

Ein häufiger Fehler in Agent-Loops: das Modell ruft dasselbe Tool mit
denselben Argumenten immer wieder auf, weil ein Fehler nicht behoben
werden kann. Schutz: ein Trick mit einer Aufruf-Historie und einem
expliziten Hinweis ans Modell, wenn ein Aufruf zum dritten Mal kommt.

Voraussetzung:
    pip install anthropic
    ANTHROPIC_API_KEY gesetzt
"""
import anthropic


# Demo-Tool und Funktionen
tools = [
    {
        "name": "datenbank_abfragen",
        "description": "Holt Daten aus der internen Datenbank.",
        "input_schema": {
            "type": "object",
            "properties": {"tabelle": {"type": "string"}},
            "required": ["tabelle"],
        },
    }
]


def datenbank_abfragen(tabelle: str) -> str:
    """Demo-Funktion. Wirft bei unbekannter Tabelle einen Fehler."""
    bekannte = {"verkaeufe": "100 Datensätze",
                "kunden": "200 Datensätze"}
    if tabelle not in bekannte:
        raise KeyError(f"Tabelle '{tabelle}' existiert nicht.")
    return bekannte[tabelle]


funktionen = {"datenbank_abfragen": datenbank_abfragen}


def text_aus_antwort(antwort) -> str:
    for block in antwort.content:
        if block.type == "text":
            return block.text
    return ""


def tool_loop(client: anthropic.Anthropic, frage: str,
              max_runden: int = 10) -> str:
    """Tool-Loop mit Schutz gegen Endlos-Wiederholungen."""
    nachrichten: list = [{"role": "user", "content": frage}]
    aufrufs_historie: list = []

    for runde in range(max_runden):
        antwort = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            tools=tools,
            messages=nachrichten,
        )
        nachrichten.append({"role": "assistant", "content": antwort.content})

        if antwort.stop_reason != "tool_use":
            return text_aus_antwort(antwort)

        tool_results = []
        for block in antwort.content:
            if block.type != "tool_use":
                continue

            # Signatur des Aufrufs: Name + Argumente
            signatur = (block.name,
                        tuple(sorted(block.input.items())))

            # Wenn der gleiche Aufruf schon zweimal vorkam: Modell warnen
            if aufrufs_historie.count(signatur) >= 2:
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": ("Dieser Aufruf wurde bereits zweimal "
                                "mit denselben Argumenten gemacht. "
                                "Bitte ändere die Strategie."),
                    "is_error": True,
                })
                continue

            aufrufs_historie.append(signatur)

            try:
                ergebnis = funktionen[block.name](**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(ergebnis),
                })
            except Exception as e:
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": f"Fehler: {type(e).__name__}: {e}",
                    "is_error": True,
                })

        nachrichten.append({"role": "user", "content": tool_results})

    return "Maximale Anzahl Runden erreicht ohne Antwort."


def main() -> None:
    client = anthropic.Anthropic()

    # Frage, die das Modell auf eine nicht-existente Tabelle führen könnte
    frage = "Wie viele Lieferanten haben wir in der Datenbank?"

    print(f"Frage: {frage}\n")
    print("Tool-Loop mit Wiederholungs-Schutz läuft...\n")
    antwort = tool_loop(client, frage)

    print("\nFinale Antwort:")
    print("-" * 60)
    print(antwort)


if __name__ == "__main__":
    main()
