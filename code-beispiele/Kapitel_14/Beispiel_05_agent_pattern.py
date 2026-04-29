"""
Kapitel 14 - Beispiel 05: Agent-Pattern

Im Gegensatz zur Pipeline lässt der Agent dem Modell die Wahl, wie viele
Tool-Aufrufe nötig sind und in welcher Reihenfolge.

Hier die Skelett-Schleife. In Kombination mit Beispiel_07 (Wiederholungs-
Schutz) wird das ein robuster Agent.
"""


# Mocks für die Demo
class MockLLM:
    def __init__(self) -> None:
        self.aufrufe = 0

    def frage_mit_tools(self, nachrichten: list, tools: list):
        """Simuliert ein LLM, das nach 2 Tool-Aufrufen fertig ist."""
        self.aufrufe += 1
        if self.aufrufe < 3:
            class Antwort:
                stop_reason = "tool_use"
                content = [type("Block", (), {
                    "type": "tool_use",
                    "name": "demo_tool",
                    "id": f"call_{self.aufrufe}",
                    "input": {"x": self.aufrufe},
                })()]
            return Antwort()
        else:
            class Antwort:
                stop_reason = "end_turn"
                content = [type("Block", (), {
                    "type": "text",
                    "text": "Fertig nach mehreren Tool-Runden."
                })()]
            return Antwort()


def text_aus_antwort(antwort) -> str:
    for block in antwort.content:
        if block.type == "text":
            return block.text
    return ""


def agent_loop(frage: str, max_runden: int = 15) -> str:
    """Klassische Agent-Schleife.

    Modell darf so viele Tool-Aufrufe machen wie es will, bis
    stop_reason != 'tool_use' oder bis das Maximum erreicht ist.
    """
    llm = MockLLM()
    alle_tools: list = []  # Hier kämen die echten Tools rein
    funktionen: dict = {"demo_tool": lambda x: f"Ergebnis {x}"}

    nachrichten: list = [{"role": "user", "content": frage}]

    for runde in range(max_runden):
        print(f"  [Runde {runde + 1}] Frage Modell ab...")
        antwort = llm.frage_mit_tools(nachrichten, tools=alle_tools)
        nachrichten.append({"role": "assistant", "content": antwort.content})

        if antwort.stop_reason != "tool_use":
            print("  -> Modell ist fertig")
            return text_aus_antwort(antwort)

        # Alle Tool-Aufrufe der Runde ausführen
        tool_results = []
        for block in antwort.content:
            if block.type == "tool_use":
                print(f"  -> Tool: {block.name}({block.input})")
                ergebnis = funktionen[block.name](**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(ergebnis),
                })

        nachrichten.append({"role": "user", "content": tool_results})

    return "Maximale Runden erreicht."


def main() -> None:
    print("Agent-Pattern: Modell entscheidet über Reihenfolge\n")
    antwort = agent_loop("Mache irgendwas Interessantes mit dem demo_tool.")
    print(f"\nFinale Antwort: {antwort}")
    print()
    print("Wann Agent statt Pipeline?")
    print("  - Bei explorativen Aufgaben (Recherche, Analyse).")
    print("  - Wenn die Schritt-Anzahl variabel ist.")
    print("  - Wenn das Ergebnis eines Schritts den nächsten bestimmt.")
    print()
    print("Wann Pipeline besser?")
    print("  - Bei kritischen Aktionen (E-Mails, Buchungen).")
    print("  - Wenn Reihenfolge garantiert sein muss.")
    print("  - Wenn deterministische Tests gefordert sind.")


if __name__ == "__main__":
    main()
