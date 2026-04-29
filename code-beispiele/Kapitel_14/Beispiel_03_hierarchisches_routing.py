"""
Kapitel 14 - Beispiel 03: Hierarchisches Tool-Routing

Wenn du viele Tools hast (10+), wird's für das Modell schwerer, das
richtige auszuwählen. Lösung: Erst klassifizieren, welcher Bereich
gemeint ist, dann nur diese Tools dem Modell zeigen.

Hier mit Mock-LLM zur Demonstration.
"""


# Mapping: Bereich -> Tool-Namen
TOOL_GRUPPEN: dict[str, list[str]] = {
    "FINANZ": ["zinseszins_berechnen", "bilanz_pruefen", "mwst_aufschluesseln"],
    "WISSEN": ["wissensbasis_suchen", "dokument_lesen"],
    "KALENDER": ["termin_eintragen", "termine_anzeigen"],
    "WEB": ["web_suchen", "url_lesen"],
    "KEINE": [],
}


KLASSIFIKATOR_PROMPT = """Welcher Aufgabenbereich passt
am besten zur folgenden Frage? Antworte ausschließlich mit
einem der folgenden Codes:

- FINANZ: Berechnungen mit Geld, Zinsen, Steuern, Bilanzen.
- WISSEN: Fragen zu Inhalten von Büchern und Dokumenten.
- KALENDER: Termine, Erinnerungen, Datumsoperationen.
- WEB: Aktuelle Informationen aus dem Internet.
- KEINE: Allgemeine Konversation, kein Tool nötig.

Frage: {frage}

Code:"""


# Mock-LLM zur Demo
class MockLLM:
    KLASSIFIKATIONEN = {
        "Wie hoch ist die MwSt auf 119 EUR?": "FINANZ",
        "Was steht im dritten Kapitel meines Mathebuchs?": "WISSEN",
        "Wann habe ich morgen meinen Zahnarzttermin?": "KALENDER",
        "Wie ist das Wetter in Berlin gerade?": "WEB",
        "Erzähl mir einen Witz.": "KEINE",
    }

    def frage(self, prompt: str, temperatur: float = 0.0) -> str:
        # Aus dem Prompt die eigentliche Frage extrahieren
        for f, k in self.KLASSIFIKATIONEN.items():
            if f in prompt:
                return k
        return "KEINE"


def waehle_tool_gruppe(frage: str, llm) -> str:
    """Klassifiziert die Anfrage in eine Tool-Gruppe."""
    prompt = KLASSIFIKATOR_PROMPT.format(frage=frage)
    antwort = llm.frage(prompt, temperatur=0.0)
    return antwort.strip().upper()


def chat(frage: str, llm) -> tuple[str, list[str]]:
    """Wählt Tool-Gruppe und liefert die zu aktivierenden Tools zurück."""
    gruppe = waehle_tool_gruppe(frage, llm)
    aktive_tools = TOOL_GRUPPEN.get(gruppe, [])
    return gruppe, aktive_tools


def main() -> None:
    llm = MockLLM()

    fragen = [
        "Wie hoch ist die MwSt auf 119 EUR?",
        "Was steht im dritten Kapitel meines Mathebuchs?",
        "Wann habe ich morgen meinen Zahnarzttermin?",
        "Wie ist das Wetter in Berlin gerade?",
        "Erzähl mir einen Witz.",
    ]

    print("Hierarchisches Routing in Aktion")
    print("=" * 60)
    for frage in fragen:
        gruppe, tools = chat(frage, llm)
        print(f"\nFrage:  {frage}")
        print(f"Gruppe: {gruppe}")
        print(f"Aktive Tools: {tools or '(keine)'}")

    print()
    print("Vorteil: Statt 10+ Tools sieht das Modell pro Anfrage nur")
    print("die 2-3 relevanten. Das verbessert die Trefferquote bei der")
    print("Tool-Auswahl deutlich.")


if __name__ == "__main__":
    main()
