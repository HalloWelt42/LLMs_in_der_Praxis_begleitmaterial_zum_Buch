"""
Kapitel 10 - Beispiel 04: Trainierten Adapter aus Python nutzen (MLX)

Nach dem Training kannst du den Adapter direkt in Python laden, mit dem
load()-Aufruf von mlx_lm. Praktisch, um den Adapter in eine größere
Anwendung einzubetten.

Voraussetzung (Mac mit Apple Silicon):
    pip install mlx mlx-lm
    Adapter unter ./adapter (aus Beispiel 03 trainiert)
"""
from mlx_lm import load, generate


def main() -> None:
    print("Lade Modell mit Adapter...")
    modell, tokenizer = load(
        "mlx-community/Llama-3.1-8B-Instruct-4bit",
        adapter_path="./adapter",
    )
    print("Bereit.\n")

    # Wir nutzen das Chat-Template, damit der Prompt ins richtige
    # Format für das Instruct-Modell kommt
    user_nachricht = (
        "Extrahiere: Rechnung 5021 vom 1.7.2024 über 89 EUR"
    )

    prompt = tokenizer.apply_chat_template(
        [{"role": "user", "content": user_nachricht}],
        tokenize=False,
        add_generation_prompt=True,
    )

    print(f"Eingabe: {user_nachricht}\n")
    print("Generiere Antwort...")

    antwort = generate(
        modell,
        tokenizer,
        prompt=prompt,
        max_tokens=100,
        verbose=False,
    )

    print(f"\nAntwort: {antwort}")

    print()
    print("Wenn das Training erfolgreich war, kommt hier strukturiertes")
    print("JSON heraus, statt einer freien Erklärung.")


if __name__ == "__main__":
    main()
