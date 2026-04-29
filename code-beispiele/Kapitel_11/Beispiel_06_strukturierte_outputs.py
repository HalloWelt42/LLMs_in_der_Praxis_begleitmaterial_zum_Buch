"""
Kapitel 11 - Beispiel 06: Strukturierte Outputs per Tool erzwingen

Trick: Wenn du strukturiertes JSON aus dem Modell willst (statt Fließtext),
definierst du ein "Tool", das nichts tut, aber dessen Schema die gewünschte
Struktur vorgibt. Das Modell wird gezwungen, dieses Tool aufzurufen, und
seine Argumente sind genau das gewünschte JSON.

Voraussetzung:
    pip install anthropic
"""
import anthropic


# Das "Tool" hat keine echte Funktion - es definiert nur die Output-Struktur
tools_strukturiert = [{
    "name": "rechnung_strukturieren",
    "description": "Strukturiert eine Rechnung in einzelne Felder.",
    "input_schema": {
        "type": "object",
        "properties": {
            "rechnungsnummer": {"type": "string"},
            "datum": {
                "type": "string",
                "description": "ISO-Format YYYY-MM-DD",
            },
            "betrag": {"type": "number"},
            "waehrung": {"type": "string"},
        },
        "required": ["rechnungsnummer", "datum", "betrag", "waehrung"],
    }
}]


def main() -> None:
    client = anthropic.Anthropic()

    rechnungstext = "Rechnung Nr. 4711 vom 12.05.2024, Betrag: 199,00 EUR"

    print(f"Eingabe: {rechnungstext}\n")
    print("Frage Modell ab, mit erzwungenem Tool-Aufruf...")

    antwort = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        tools=tools_strukturiert,
        # Das Modell MUSS dieses Tool aufrufen, kein freier Text:
        tool_choice={"type": "tool", "name": "rechnung_strukturieren"},
        messages=[{
            "role": "user",
            "content": (
                f"Strukturiere die folgende Rechnung in die Felder "
                f"des Tools:\n\n{rechnungstext}"
            ),
        }],
    )

    # Das Tool-Input enthält das gewünschte JSON
    for block in antwort.content:
        if block.type == "tool_use":
            print("Strukturierter Output:")
            print("-" * 60)
            for schluessel, wert in block.input.items():
                print(f"  {schluessel:<20} {wert}")

    print()
    print("So bekommst du garantiert valides JSON, das dem Schema entspricht.")
    print("Wenn das Tool tatsächlich Logik hätte, würde sie nach diesem")
    print("Schritt aufgerufen - hier wollen wir aber nur den strukturierten")
    print("Output und nicht einen weiteren Round-Trip ans Modell.")


if __name__ == "__main__":
    main()
