"""
Kapitel 9 - Beispiel 01: QLoRA-Setup mit transformers und peft

Lädt ein 8B-Modell in 4-Bit-Quantisierung (NF4) und setzt einen
LoRA-Adapter darauf. Auf einer NVIDIA-GPU mit 16+ GB VRAM lauffähig.

Auf Mac mit Apple Silicon: nicht hier, sondern Beispiel 05 mit MLX.

Voraussetzung:
    pip install torch transformers peft bitsandbytes accelerate
    Hugging-Face-Token (huggingface-cli login) für gated Llama-Repos.
"""
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
from peft import LoraConfig, get_peft_model


def main() -> None:
    modell_name = "meta-llama/Llama-3.1-8B"

    print("Konfiguriere 4-Bit-Quantisierung (QLoRA-Stil)...")
    # NF4 ist das spezielle 4-Bit-Format aus dem QLoRA-Paper.
    # Double Quantization spart nochmal Speicher, indem auch die
    # Quantisierungs-Konstanten quantisiert werden.
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",          # NormalFloat 4
        bnb_4bit_use_double_quant=True,     # Double Quantization
        bnb_4bit_compute_dtype=torch.bfloat16,
    )

    print(f"Lade Basismodell: {modell_name}")
    print("(Dies braucht etwa 6 GB VRAM in 4-Bit.)")
    modell = AutoModelForCausalLM.from_pretrained(
        modell_name,
        quantization_config=bnb_config,
        device_map="auto",
    )
    tokenizer = AutoTokenizer.from_pretrained(modell_name)

    print("\nKonfiguriere LoRA-Adapter...")
    # r=16 ist ein typischer Mittelwert. Höher = mehr Kapazität, mehr Speicher.
    # target_modules: nur die Attention-Matrizen bekommen Adapter.
    # Das ist die häufigste Wahl, kann aber je nach Aufgabe erweitert werden.
    lora_config = LoraConfig(
        r=16,                       # Rang
        lora_alpha=32,              # Skalierungsfaktor (oft 2*r)
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",
        ],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )

    # Adapter ans Modell heften
    modell = get_peft_model(modell, lora_config)
    modell.print_trainable_parameters()

    print()
    print("Beobachtung: Nur ~0,5 Prozent der Parameter werden trainiert,")
    print("der Rest des Modells bleibt eingefroren in 4-Bit.")
    print("Genau das macht das Training auf einer einzelnen GPU möglich.")


if __name__ == "__main__":
    main()
