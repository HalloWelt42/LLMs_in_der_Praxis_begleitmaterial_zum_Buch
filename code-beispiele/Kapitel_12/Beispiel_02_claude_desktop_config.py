"""
Kapitel 12 - Beispiel 02: Claude Desktop für MCP-Server konfigurieren

Damit Claude Desktop deinen MCP-Server findet, trägst du ihn in der
zentralen Konfigurationsdatei ein. Pfad je nach Betriebssystem unterschiedlich.

Dieses Skript zeigt nur das Format und die Pfade - ist also Doku, kein
ausführbarer Service. Es schreibt aber als Service eine Beispiel-Konfiguration
nach Standard-Output.
"""
import json
import platform
from pathlib import Path


def konfig_pfad() -> Path:
    """Gibt den Pfad zur Claude-Desktop-Konfigurationsdatei zurück."""
    system = platform.system()
    if system == "Darwin":   # macOS
        return Path.home() / "Library" / "Application Support" / "Claude" / \
               "claude_desktop_config.json"
    elif system == "Windows":
        return Path.home() / "AppData" / "Roaming" / "Claude" / \
               "claude_desktop_config.json"
    else:  # Linux
        return Path.home() / ".config" / "Claude" / "claude_desktop_config.json"


# Beispiel-Konfiguration mit unserem Finanz-Tools-Server
BEISPIEL_KONFIG = {
    "mcpServers": {
        "finanz-tools": {
            "command": "python",
            "args": ["/Pfad/zu/deinem/server.py"],
        }
    }
}


def main() -> None:
    print("Claude Desktop MCP-Konfiguration")
    print("=" * 70)
    print()
    print(f"Konfigurationsdatei auf diesem System ({platform.system()}):")
    print(f"  {konfig_pfad()}")
    print()
    print("Inhalt der Konfiguration (als Vorlage):")
    print("-" * 70)
    print(json.dumps(BEISPIEL_KONFIG, indent=2, ensure_ascii=False))
    print()
    print("Schritte zur Einrichtung:")
    print("  1. Diese Datei öffnen oder anlegen.")
    print("  2. 'mcpServers'-Block ergänzen, wie oben gezeigt.")
    print("  3. Pfad bei 'args' auf deine eigene server.py anpassen.")
    print("  4. Claude Desktop neu starten.")
    print("  5. Im Chat sollte das Tool jetzt sichtbar sein.")
    print()
    print("Tipp: Mehrere Server gleichzeitig sind möglich.")
    print("Einfach unter 'mcpServers' weitere Einträge anlegen.")


if __name__ == "__main__":
    main()
