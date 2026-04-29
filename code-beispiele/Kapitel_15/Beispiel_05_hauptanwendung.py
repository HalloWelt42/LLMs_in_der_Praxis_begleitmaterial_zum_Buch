"""
Kapitel 15 - Beispiel 05: Hauptanwendung des persönlichen Wissensagenten

Hier kommt alles zusammen:
  - RAG-Modul (Beispiel 03) liefert relevante Buch-Auszüge.
  - ToolBridge (Beispiel 04) stellt MCP-Tools zur Verfügung.
  - LLM (Anthropic Claude) orchestriert das Ganze.

Bei jeder Frage wird zuerst die Wissensbasis durchsucht, der gefundene
Kontext wird in den Prompt eingebaut, dann läuft der Tool-Loop für
Berechnungen.

Voraussetzung:
    pip install mcp anthropic sqlite-vec sentence-transformers
    Indexierte Datenbank (Beispiel 02).
    MCP-Server-Datei (Kapitel 13, Beispiel 05).
    Umgebungsvariable ANTHROPIC_API_KEY.

Aufruf:
    python Beispiel_05_hauptanwendung.py
"""
import asyncio
import sqlite3
from contextlib import AsyncExitStack

import anthropic
import sqlite_vec
from sentence_transformers import SentenceTransformer, CrossEncoder
import struct

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# ----- Konfiguration -----

DB_PFAD = "wissen.db"
SERVER_SCRIPT = "../Kapitel_13/Beispiel_05_kompletter_server.py"

CLIENT = anthropic.Anthropic()

SYSTEM_PROMPT = """Du bist ein hilfreicher persönlicher Wissensagent.
Du hast Zugang zu zwei Fähigkeiten:

1. Du kannst auf eine Sammlung von Büchern zugreifen, die der Nutzer
besitzt. Bei jeder Frage werden dir relevante Auszüge automatisch
mitgeliefert. Beantworte Fragen zu Buchinhalten primär aus diesen
Auszügen. Wenn die Antwort nicht in den Auszügen steht, sage das.

2. Du kannst Tools aufrufen, um Berechnungen durchzuführen --
besonders für alles mit Zahlen, Geld, Zinsen, Steuern, Bilanzen.
Verwende sie immer, wenn eine Aufgabe Berechnungen verlangt.
Rechne NIE selbst, wenn ein passendes Tool existiert.

Bei jeder Antwort:
- Nenne die Buchquelle, wenn du dich auf einen Auszug stützt.
- Erkläre kurz deine Vorgehensweise, wenn die Aufgabe mehrstufig ist.
"""


# ----- RAG-Komponenten (gekürzt, siehe Beispiel 03) -----

EMB_MODELL = SentenceTransformer("BAAI/bge-m3")
RERANK_MODELL = CrossEncoder("BAAI/bge-reranker-v2-m3")


def packe_vektor(vek):
    return struct.pack(f"{len(vek)}f", *vek)


def hole_kontext(con, frage: str, n_final: int = 5) -> list[dict]:
    """Vereinfachte Version - die volle siehe Beispiel 03."""
    versuch_anfrage = " OR ".join(w for w in frage.split() if len(w) > 2) \
                      or frage

    bm25_ids = []
    try:
        bm25_ids = [r[0] for r in con.execute(
            "SELECT rowid FROM chunks_fts WHERE chunks_fts MATCH ? "
            "ORDER BY rank LIMIT 30",
            (versuch_anfrage,)
        ).fetchall()]
    except sqlite3.OperationalError:
        pass

    frage_vek = EMB_MODELL.encode([frage], normalize_embeddings=True)[0]
    vek_ids = [r[0] for r in con.execute(
        "SELECT chunk_id FROM chunks_vec "
        "WHERE embedding MATCH ? AND k = 30 ORDER BY distance",
        (packe_vektor(frage_vek.tolist()),)
    ).fetchall()]

    scores = {}
    for liste in (bm25_ids, vek_ids):
        for rang, cid in enumerate(liste, start=1):
            scores[cid] = scores.get(cid, 0.0) + 1 / (60 + rang)

    if not scores:
        return []

    chunk_ids = sorted(scores, key=lambda c: -scores[c])
    platzhalter = ",".join("?" * len(chunk_ids))
    rohdaten = con.execute(
        f"SELECT id, text, quelle, kapitel FROM chunks "
        f"WHERE id IN ({platzhalter})",
        chunk_ids
    ).fetchall()
    nach_id = {r[0]: r for r in rohdaten}

    paare = [(frage, nach_id[cid][1]) for cid in chunk_ids if cid in nach_id]
    rerank_scores = RERANK_MODELL.predict(paare)

    indices = sorted(range(len(rerank_scores)),
                     key=lambda i: -rerank_scores[i])[:n_final]
    return [
        {
            "text": nach_id[chunk_ids[i]][1],
            "quelle": nach_id[chunk_ids[i]][2],
            "kapitel": nach_id[chunk_ids[i]][3],
            "score": float(rerank_scores[i]),
        }
        for i in indices if chunk_ids[i] in nach_id
    ]


# ----- ToolBridge (gekürzt, siehe Beispiel 04) -----

class ToolBridge:
    def __init__(self, server_script: str) -> None:
        self.server_params = StdioServerParameters(
            command="python", args=[server_script]
        )
        self.tools_metadaten: list[dict] = []
        self._session = None
        self._stack = None

    async def starten(self):
        self._stack = AsyncExitStack()
        read, write = await self._stack.enter_async_context(
            stdio_client(self.server_params)
        )
        self._session = await self._stack.enter_async_context(
            ClientSession(read, write)
        )
        await self._session.initialize()
        antwort = await self._session.list_tools()
        for t in antwort.tools:
            self.tools_metadaten.append({
                "name": t.name,
                "description": t.description or "",
                "input_schema": t.inputSchema,
            })

    async def aufrufen(self, name: str, args: dict) -> str:
        ergebnis = await self._session.call_tool(name, args)
        teile = [b.text for b in ergebnis.content if hasattr(b, "text")]
        return "\n".join(teile)

    async def beenden(self):
        if self._stack:
            await self._stack.aclose()


# ----- Hauptlogik -----

async def antworte(frage: str, con, bridge: ToolBridge) -> str:
    """Komplette Antwort-Pipeline: RAG-Kontext + Tool-Loop."""

    # 1. Wissensbasis durchsuchen
    treffer = hole_kontext(con, frage, n_final=5)

    if treffer:
        kontext_block = "\n\n---\n\n".join(
            f"[Quelle {i + 1}: {t['quelle']}, Kapitel: {t['kapitel']}]\n{t['text']}"
            for i, t in enumerate(treffer)
        )
        user_msg = (
            f"Relevante Auszüge aus deiner Buchsammlung:\n\n"
            f"{kontext_block}\n\n---\n\nFrage: {frage}"
        )
    else:
        user_msg = frage

    nachrichten = [{"role": "user", "content": user_msg}]

    # 2. Tool-Loop
    for runde in range(10):
        antwort = CLIENT.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=bridge.tools_metadaten,
            messages=nachrichten,
        )
        nachrichten.append({"role": "assistant", "content": antwort.content})

        if antwort.stop_reason != "tool_use":
            for block in antwort.content:
                if block.type == "text":
                    return block.text
            return ""

        tool_results = []
        for block in antwort.content:
            if block.type == "tool_use":
                try:
                    ergebnis = await bridge.aufrufen(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": ergebnis,
                    })
                except Exception as e:
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": f"Fehler: {type(e).__name__}: {e}",
                        "is_error": True,
                    })

        nachrichten.append({"role": "user", "content": tool_results})

    return "Maximale Anzahl Tool-Runden erreicht."


async def haupt() -> None:
    """Interaktive Schleife: Frage eingeben, Antwort bekommen."""
    print("Persönlicher Wissensagent")
    print("=" * 60)

    # DB öffnen
    con = sqlite3.connect(DB_PFAD)
    con.enable_load_extension(True)
    sqlite_vec.load(con)
    con.enable_load_extension(False)

    # MCP-Bridge starten
    bridge = ToolBridge(SERVER_SCRIPT)
    await bridge.starten()
    print(f"MCP-Tools verfügbar: {[t['name'] for t in bridge.tools_metadaten]}")
    print()

    try:
        while True:
            try:
                frage = input("Frage> ").strip()
            except (EOFError, KeyboardInterrupt):
                break

            if not frage:
                continue
            if frage.lower() in ("quit", "exit", "q"):
                break

            print("\nDenke nach...\n")
            antwort = await antworte(frage, con, bridge)
            print("Antwort:")
            print("-" * 60)
            print(antwort)
            print()

    finally:
        await bridge.beenden()
        con.close()
        print("Tschüss.")


def main() -> None:
    asyncio.run(haupt())


if __name__ == "__main__":
    main()
