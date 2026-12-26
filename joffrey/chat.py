"""Talk to Joffrey in the terminal, against the invented shop.

    uv run python -m joffrey.chat            # RAG
    uv run python -m joffrey.chat --full     # stage 0: the whole KB in the prompt
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from joffrey.agent.host import Host, Turn, gemini
from joffrey.kb.embeddings import GeminiEmbedder
from joffrey.kb.retriever import Retriever

ROOT = Path(__file__).resolve().parents[1]


def show(turn: Turn, verbose: bool) -> None:
    if verbose:
        print(f"  [docs: {', '.join(turn.docs_used[:8])}]")
        print(f"  [tools: {', '.join(c['name'] for c in turn.tool_calls) or 'none'}; "
              f"{turn.model_calls} model calls, {turn.input_tokens:,} input tokens]")
    if turn.text:
        print(f"Joffrey: {turn.text}")
    if turn.ask_user:
        print(f"Joffrey: {turn.ask_user.get('message', '')} {turn.ask_user.get('question', '')}")
        for o in turn.ask_user.get("options", []):
            print(f"   - {o}")
    for c in turn.approval or []:
        print(f"  APPROVAL NEEDED: {c['name']} {json.dumps(c['args'])}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="put the whole KB in the prompt (stage 0)")
    ap.add_argument("--partner", action="store_true", help="a Partner-portal session")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    load_dotenv(ROOT / ".env")
    sys.stdout.reconfigure(encoding="utf-8")
    host = Host(Retriever(ROOT / "kb", GeminiEmbedder(cache_dir=ROOT / ".cache")), gemini(),
                "full" if args.full else "rag")
    conv = host.new_conversation()
    print("Shop: Lumen & Clay (invented). Ctrl+C to quit.")
    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if not text:
            continue
        turn = host.send(conv, text, args.partner)
        show(turn, args.verbose)
        while turn.approval:
            click = input("Approve? [y/N] ").strip().lower()
            turn = host.approve(conv) if click == "y" else host.reject(conv)
            show(turn, args.verbose)


if __name__ == "__main__":
    main()
