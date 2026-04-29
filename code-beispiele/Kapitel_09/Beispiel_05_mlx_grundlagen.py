"""
Kapitel 9 - Beispiel 05: MLX auf Apple Silicon

MLX ist Apples natives ML-Framework. Auf Mac mit M-Chip ist es
deutlich schneller als PyTorch+MPS und sehr speicher-effizient
durch Unified Memory.

Das eigentliche LoRA-Training startest du per Kommandozeile (siehe Kapitel 10).
Dieses Skript zeigt nur das Laden eines Modells und einfache Generation.

Voraussetzung (nur auf macOS mit Apple Silicon):
    pip install mlx mlx-lm
"""
from mlx_lm import load, generate


def main() -> None:
    print("Lade MLX-Modell (Llama 3.1 8B in 4-Bit)...")
    print("(Beim ersten Mal Download ca. 5 GB)")

    # mlx-community ist die HF-Org mit fertig-konvertierten MLX-Modellen
    modell, tokenizer = load("mlx-community/Llama-3.1-8B-Instruct-4bit")

    print("Modell geladen.\n")

    prompt = "Frage: Was ist die Hauptstadt von Frankreich?\nAntwort:"

    # Der Aufruf-Stil von mlx_lm.generate ist je nach Version leicht
    # unterschiedlich. Hier die häufigste Form:
    print(f"Prompt: {prompt}\n")
    print("Generierung...")
    antwort = generate(
        modell,
        tokenizer,
        prompt=prompt,
        max_tokens=50,
        verbose=False,
    )
    print(f"\nAntwort:\n{antwort}")

    print()
    print("Hinweise:")
    print("- Auf Mac mit 16+ GB Unified Memory läuft das Modell flüssig.")
    print("- Für LoRA-Training siehe Kapitel 10, Beispiel 02 (Kommandozeile).")
    print("- mlx-community/ enthält viele fertig konvertierte Modelle.")


if __name__ == "__main__":
    main()
