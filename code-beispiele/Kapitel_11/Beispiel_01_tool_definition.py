"""
Kapitel 11 - Beispiel 01: Tool-Definition für Function Calling

Bevor das Modell ein Tool aufrufen kann, beschreiben wir es im JSON-Schema-
Format. Drei Pflichtfelder: name, description, input_schema.

Die description ist die wichtigste Eingabe für das Modell. Sie entscheidet,
ob das Modell das Tool richtig auswählt und korrekt benutzt.
"""
import json


# Tool-Definition für einen Zinseszinsrechner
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
                "kapital": {
                    "type": "number",
                    "description": "Das Anfangskapital in Euro.",
                },
                "zinssatz_prozent": {
                    "type": "number",
                    "description": (
                        "Der jährliche Zinssatz in Prozent, "
                        "z.B. 3.5 für 3,5%."
                    ),
                },
                "jahre": {
                    "type": "integer",
                    "description": "Die Laufzeit in vollen Jahren.",
                },
            },
            "required": ["kapital", "zinssatz_prozent", "jahre"],
        },
    }
]


def main() -> None:
    print("Tool-Definition (im OpenAI/Anthropic-Format):")
    print("=" * 70)
    print(json.dumps(tools, indent=2, ensure_ascii=False))
    print()
    print("Wichtige Punkte:")
    print("- 'name': Programmatischer Name, das Modell ruft genau diesen auf.")
    print("- 'description': Erklärt WANN und WOZU das Tool genutzt wird.")
    print("  Schlechte description = falsche oder fehlende Aufrufe.")
    print("- 'input_schema': JSON-Schema. type/description je Argument.")
    print("- 'required': Liste der Pflicht-Argumente.")
    print()
    print("Tipp: Schreibe descriptions wie für einen Praktikanten -")
    print("nicht wie für einen Reviewer. Konkret, mit Beispielen.")


if __name__ == "__main__":
    main()
