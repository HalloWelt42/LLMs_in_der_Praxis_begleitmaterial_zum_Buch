# Code-Beispiele zum Buch "LLMs in der Praxis"

Pro Kapitel ein Ordner, pro Beispiel eine eigenständige `.py`-Datei.
Alle Skripte laufen direkt mit `python <datei>.py`, soweit die jeweiligen
Voraussetzungen installiert sind (siehe Docstring der Datei).

## Struktur

```
code-beispiele/
├── Kapitel_02/   Tokens und Chat-Format
├── Kapitel_04/   RAG-Konzept
├── Kapitel_05/   Embeddings und semantische Suche
├── Kapitel_06/   FTS5, Vektor-Suche, Hybrid-Suche, RRF
├── Kapitel_07/   Chunking-Strategien, EPUB-Extraktion
├── Kapitel_08/   Re-Ranking, Query Rewriting, HyDE
├── Kapitel_09/   QLoRA, LoRA-Adapter, MLX
├── Kapitel_10/   Trainingsdaten, MLX-Training
├── Kapitel_11/   Function Calling
├── Kapitel_12/   MCP-Server und -Client
├── Kapitel_13/   Finanz-Spezialisten als MCP-Tools
├── Kapitel_14/   Tool-Routing, Pipeline vs. Agent
└── Kapitel_15/   Persönlicher Wissensagent (Gesamtsystem)
```

Hinweis: Kapitel 1 und 3 sind reine Theorie-Kapitel, deshalb keine Skripte.

## Konventionen

- Deutsche Umlaute in Kommentaren und Print-Ausgaben (kein ae/oe/ue).
- Variablennamen auf Deutsch, wo es lesbar ist.
- Type-Hints durchgehend, soweit Python 3.10+ erlaubt.
- Eigenständige Skripte mit `if __name__ == "__main__": main()`.
- Mocks für externe Abhängigkeiten, wo das das Beispiel klarer macht.

## Voraussetzungen einrichten

Empfohlen: Pro Buch-Projekt ein eigenes virtuelles Environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Je nach Kapitel unterschiedliche Pakete. Im Docstring jeder Datei steht,
was nötig ist. Sammlung der wichtigsten Pakete:

```bash
# Embeddings und Re-Ranking
pip install sentence-transformers numpy

# RAG-Pipeline
pip install sqlite-vec ebooklib beautifulsoup4 pypdf

# Tokenisierung
pip install tiktoken

# LLM-Clients
pip install anthropic openai

# MCP
pip install mcp pydantic

# Training (auf Mac mit Apple Silicon)
pip install mlx mlx-lm

# Training (auf NVIDIA-GPU)
pip install torch transformers peft bitsandbytes accelerate
```

## Schnellstart

```bash
# Reine Logik, keine externen Abhängigkeiten
python Kapitel_06/Beispiel_06_rrf.py
python Kapitel_05/Beispiel_01_kosinus_aehnlichkeit.py

# Mit kleinen Pip-Installationen
python Kapitel_02/Beispiel_01_tokenisierung.py        # tiktoken
python Kapitel_06/Beispiel_01_fts5_grundlagen.py      # nur Standard-Lib

# Mit Embedding-Modell (~2 GB Download beim ersten Mal)
python Kapitel_05/Beispiel_02_embeddings_bge_m3.py

# Mit API-Key
ANTHROPIC_API_KEY=... python Kapitel_11/Beispiel_02_erste_anfrage.py

# Auf macOS mit Apple Silicon
python Kapitel_09/Beispiel_05_mlx_grundlagen.py
```

## Reihenfolge zum Lernen

Wenn du systematisch durcharbeiten willst:

1. **Kapitel 2** - Tokens und Chat-Format verstehen
2. **Kapitel 5** - Embeddings und Kosinusähnlichkeit
3. **Kapitel 6** - FTS5, Vektor-Suche, RRF, Hybrid-Suche
4. **Kapitel 7** - Chunking-Strategien
5. **Kapitel 8** - Re-Ranking
6. **Kapitel 11** - Function Calling
7. **Kapitel 12** - MCP-Server und -Client
8. **Kapitel 13** - Finanz-Tools (Kernbeispiel)
9. **Kapitel 14** - Routing und Patterns
10. **Kapitel 15** - Alles zusammen

Kapitel 9 und 10 (Adapter-Training) sind Vertiefung. Du kannst sie
überspringen, wenn du erst RAG und Tools beherrschen willst und Adapter
später dazu nimmst.
