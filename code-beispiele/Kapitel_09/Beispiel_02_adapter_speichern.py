"""
Kapitel 9 - Beispiel 02: LoRA-Adapter speichern

Nach dem Training werden nur die Adapter-Gewichte gespeichert. Das
sind typischerweise wenige hundert MB statt 16 GB für ein volles 8B-Modell.

Voraussetzung:
    pip install transformers peft
    Vorher Beispiel 01 ausgeführt (oder eigener Trainings-Run).
"""

# Pseudocode-Skript: zeigt die API, läuft aber nur sinnvoll im Anschluss
# an ein echtes Trainings-Setup. Hier dokumentiert für Referenz.


def main() -> None:
    print("Adapter-Speicherung nach Training")
    print("=" * 60)
    print()
    print("Im Anschluss an Beispiel 01 (oder einen echten Trainings-Run)")
    print("speicherst du den Adapter so:")
    print()
    print('    modell.save_pretrained("./mein-adapter")')
    print()
    print("Was wird geschrieben:")
    print("  ./mein-adapter/")
    print("    adapter_config.json    # Konfiguration (r, alpha, modules)")
    print("    adapter_model.bin      # Die trainierten LoRA-Gewichte")
    print("    README.md              # Auto-generiert von peft")
    print()
    print("Größe: typisch 100 bis 500 MB für ein 8B-Modell mit r=16.")
    print()
    print("Diese Adapter-Dateien sind das, was du teilen oder versionieren")
    print("kannst. Das Basismodell bleibt unverändert auf seinem ursprünglichen")
    print("Speicherort.")


if __name__ == "__main__":
    main()
