"""
Kapitel 2 - Beispiel 01: Tokenisierung mit tiktoken

Zeigt, wie ein Text in Tokens zerlegt wird. Wir benutzen die tiktoken-Bibliothek
von OpenAI (illustrativ - andere Modelle nutzen andere Tokenizer).

Voraussetzung:
    pip install tiktoken
"""
import tiktoken


def main() -> None:
    # cl100k_base ist der Tokenizer von GPT-4 und neueren OpenAI-Modellen
    enc = tiktoken.get_encoding("cl100k_base")

    text = "Heute gehe ich einkaufen."
    tokens = enc.encode(text)

    print("Eingabetext: ", text)
    print(f"Anzahl Tokens: {len(tokens)}")
    print(f"Token-IDs:    {tokens}")
    print()

    # Jedes Token einzeln anzeigen, um zu sehen wie der Text zerlegt wurde
    print("Aufschlüsselung der Tokens:")
    for token_id in tokens:
        stueck = enc.decode([token_id])
        # repr() zeigt Leerzeichen sichtbar als \\x20-Zeichen
        print(f"  {token_id:>6} -> {repr(stueck)}")

    print()
    print("Faustregel für Deutsch: 1 Token entspricht etwa 3 bis 3,5 Zeichen.")
    print(f"Hier: {len(text)} Zeichen, {len(tokens)} Tokens "
          f"-> {len(text) / len(tokens):.2f} Zeichen pro Token")


if __name__ == "__main__":
    main()
