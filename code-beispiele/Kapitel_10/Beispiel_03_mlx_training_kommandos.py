"""
Kapitel 10 - Beispiel 03: MLX LoRA-Training (Kommandozeilen-Referenz)

Das eigentliche Training läuft per Kommandozeile, nicht in Python.
Dieses Skript zeigt die zentralen Kommandos und erklärt die wichtigsten
Parameter.

Voraussetzung (Mac mit Apple Silicon):
    pip install mlx mlx-lm
"""
import textwrap


KOMMANDO_TRAIN = """\
python -m mlx_lm.lora \\
    --model mlx-community/Llama-3.1-8B-Instruct-4bit \\
    --train \\
    --data ./daten \\
    --batch-size 2 \\
    --num-layers 16 \\
    --iters 1000 \\
    --learning-rate 1e-5 \\
    --adapter-path ./adapter
"""

KOMMANDO_GENERATE = """\
python -m mlx_lm.generate \\
    --model mlx-community/Llama-3.1-8B-Instruct-4bit \\
    --adapter-path ./adapter \\
    --prompt "Extrahiere die Daten: Rechnung 5021 vom 1.7.2024 über 89 EUR" \\
    --max-tokens 100
"""


PARAMETER_ERKLAERUNG = """\
--model              Welches Basismodell verwendet wird.
                     "mlx-community/..."-Pfade sind fertige Konvertierungen.

--train              Schaltet den Trainingsmodus ein. Ohne diesen Flag
                     macht --data nur Inferenz/Eval.

--data ./daten       Verzeichnis mit train.jsonl und valid.jsonl.
                     Format: messages-Array, eine Zeile pro Beispiel.

--batch-size 2       Beispiele pro Trainingsschritt. 2 ist konservativ.
                     Höher = schneller, aber mehr Speicher.

--num-layers 16      Wie viele Schichten LoRA bekommen.
                     Mehr Schichten = mehr Kapazität, mehr Speicher,
                     mehr Risiko fürs Vergessen vom Basiswissen.

--iters 1000         Anzahl Trainingsschritte. Faustregel:
                     1000 bei 200 Beispielen reicht oft, beobachte den Loss.

--learning-rate 1e-5 Wie aggressiv das Modell lernt.
                     Zu hoch -> Loss-Sprünge.
                     Zu niedrig -> langsam.
                     1e-5 bis 1e-4 ist ein guter Bereich.

--adapter-path       Wohin die Adapter-Gewichte gespeichert werden.
"""


def main() -> None:
    print("MLX LoRA-Training auf dem Mac")
    print("=" * 70)
    print()
    print("Trainings-Kommando:")
    print("-" * 70)
    print(KOMMANDO_TRAIN)

    print("Inferenz-Kommando (mit trainiertem Adapter):")
    print("-" * 70)
    print(KOMMANDO_GENERATE)

    print("Parameter-Erklärung:")
    print("-" * 70)
    print(PARAMETER_ERKLAERUNG)

    print("Tipp: Während des Trainings wird der Loss alle paar Schritte")
    print("ausgegeben. Wenn der Trainings-Loss sinkt, der Validierungs-Loss")
    print("aber steigt, hast du Overfitting - früher abbrechen oder mehr")
    print("Daten besorgen.")


if __name__ == "__main__":
    main()
