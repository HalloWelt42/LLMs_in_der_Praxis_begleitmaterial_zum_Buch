"""
Kapitel 9 - Beispiel 03: Trainierten Adapter laden und benutzen

Beim Inferenz-Setup lädst du erst das Basismodell (4-Bit-quantisiert)
und stülpst dann den Adapter darüber. Der Adapter erkennt automatisch,
zu welchem Basismodell er gehört (steht in seiner config).

Voraussetzung:
    pip install torch transformers peft bitsandbytes accelerate
"""
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
from peft import PeftModel


def main() -> None:
    modell_name = "meta-llama/Llama-3.1-8B"
    adapter_pfad = "./mein-adapter"

    print("Konfiguriere 4-Bit-Laden...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )

    print(f"Lade Basismodell: {modell_name}")
    basis = AutoModelForCausalLM.from_pretrained(
        modell_name,
        quantization_config=bnb_config,
        device_map="auto",
    )

    print(f"Lade Adapter von: {adapter_pfad}")
    modell = PeftModel.from_pretrained(basis, adapter_pfad)
    tokenizer = AutoTokenizer.from_pretrained(modell_name)

    print("\nModell mit Adapter geladen.")
    print()
    print("Du kannst jetzt wie gewohnt generieren:")
    print()

    eingabe = "Frage: Wie hoch ist die Mehrwertsteuer in Deutschland?\nAntwort:"
    inputs = tokenizer(eingabe, return_tensors="pt").to(modell.device)

    with torch.no_grad():
        ausgabe_ids = modell.generate(
            **inputs,
            max_new_tokens=50,
            do_sample=False,
        )

    antwort = tokenizer.decode(ausgabe_ids[0], skip_special_tokens=True)
    print("Antwort:")
    print(antwort)


if __name__ == "__main__":
    main()
