"""
Kapitel 9 - Beispiel 04: Adapter ins Basismodell einschmelzen

Wenn du den Adapter in Produktion ohne peft-Abhängigkeit benutzen willst
oder das fertige Modell für Inferenz-Frameworks bereitstellen möchtest,
kannst du den Adapter ins Basismodell einrechnen.

Voraussetzung:
    pip install torch transformers peft accelerate
    Adapter aus Beispiel 02 vorhanden.

Hinweis: Mergen funktioniert sauber nur, wenn das Basismodell in voller
Genauigkeit (fp16/bf16) geladen wird, nicht in 4-Bit-Quantisierung.
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel


def main() -> None:
    modell_name = "meta-llama/Llama-3.1-8B"
    adapter_pfad = "./mein-adapter"
    output_pfad = "./modell-mit-eingebackenem-adapter"

    print(f"Lade Basismodell {modell_name} in voller Genauigkeit...")
    print("(Achtung: braucht ~16 GB VRAM/RAM für 8B in bfloat16)")
    basis = AutoModelForCausalLM.from_pretrained(
        modell_name,
        torch_dtype=torch.bfloat16,
        device_map="auto",
    )

    print(f"Lade Adapter von {adapter_pfad}...")
    modell = PeftModel.from_pretrained(basis, adapter_pfad)

    print("Mergen: Adapter-Gewichte werden ins Basismodell eingerechnet...")
    modell = modell.merge_and_unload()

    print(f"Speichere fertiges Modell nach {output_pfad}...")
    modell.save_pretrained(output_pfad)

    tokenizer = AutoTokenizer.from_pretrained(modell_name)
    tokenizer.save_pretrained(output_pfad)

    print()
    print("Fertig. Das Modell unter dem Output-Pfad ist jetzt ein")
    print("eigenständiges Modell, das ohne peft geladen werden kann.")
    print()
    print("Trade-off: Dateigröße entspricht jetzt dem vollen Basismodell.")
    print("Für mehrere unterschiedliche Adapter ist es sinnvoller, sie")
    print("nicht zu mergen, sondern dynamisch zur Inferenz-Zeit anzuhängen.")


if __name__ == "__main__":
    main()
