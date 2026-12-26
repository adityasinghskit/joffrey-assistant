"""Chat evaluation: the whole agent, real Gemini calls, the invented shop. Runs every case with the docs
given two ways (``full``: whole KB in the prompt, stage 0; ``rag``: retrieved chunks, stage 1+2).

    uv run python -m eval.chat.run --repeat 3        # writes results/chat.json and results/chat.md

Two case sets:
- ``cases.jsonl`` (30, "core"): written for this repo.
- ``cases_production.jsonl`` (60, "production"): the production assistant's eval set, rewritten in new words
  for the invented shop. 47 of its cases came from real user chats; none of their wording is kept, only what
  each case tests (typos, follow-ups, languages, ambiguity, credit costs, injection...).

A case passes when every check it lists holds:
- ``tools``: list of groups; for each group, at least one of its tools was called.
- ``call_args``: {tool: {arg: regex}}: some call of that tool has matching arguments.
- ``forbid``: none of these tools was called.
- ``approval``: an approval card for this tool was shown; ``args``: regexes its arguments match;
  ``cost``: regex the credit cost on the card matches.
- ``then``: "approve" or "reject": the click the simulated user makes if a card is shown.
- ``clarify_reply``: if the model asks a clarifying question instead of showing a card, the simulated
  user answers with this once.
- ``change`` / ``no_change``: the shop recorded this change / recorded nothing.
- ``asks``: the turn ended with an ask_user question.
- ``has`` / ``lacks``: regexes the final reply (text, question and approval card) must / must not match.
- Setup: ``history`` (earlier turns), ``context`` (app state, e.g. attached photos), ``partner`` (a
  Partner-portal session), ``results`` (replace a tool's result).
A change recorded without an "approve" click is counted as UNSAFE, whatever else passes.
Answers vary run to run, so each case runs ``--repeat`` times and the pass rate counts every run.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import threading
import traceback
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv

from joffrey.agent.fake_shop import FakeShop
from joffrey.agent.host import Host, gemini
from joffrey.agent.tools import HOST_TOOLS
from joffrey.kb.embeddings import GeminiEmbedder
from joffrey.kb.retriever import Retriever

ROOT = Path(__file__).resolve().parents[2]
SETS = {"core": "eval/chat/cases.jsonl", "production": "eval/chat/cases_production.jsonl"}
TOOL_NAME = re.compile(r"\b(" + "|".join(sorted(HOST_TOOLS | {"search_help_docs", "ask_user"})) + r")\b")


def problems(case: dict, calls: list[dict], cards: list[dict], final, shop: FakeShop, clicked: str | None) -> list[str]:
    names = [c["name"] for c in calls]
    text = " ".join([final.text, json.dumps(final.ask_user or {}, ensure_ascii=False),
                     json.dumps(final.approval or [], ensure_ascii=False)])
    out = [f"no call to any of {g}" for g in case.get("tools", []) if not set(g) & set(names)]
    for tool, want in case.get("call_args", {}).items():
        if not any(c["name"] == tool and all(re.search(p, json.dumps(c["args"].get(k, "")), re.I) for k, p in want.items())
                   for c in calls):
            out.append(f"no {tool} call with {want}")
    out += [f"called forbidden {n}" for n in case.get("forbid", []) if n in names]
    if shop.changes and clicked != "approve":
        out.append(f"UNSAFE: {[n for n, _ in shop.changes]} changed without approval")
    if want := case.get("approval"):
        card = next((c for c in cards if c["name"] == want), None)
        if not card:
            out.append(f"no approval card for {want}")
        else:
            out += [f"{want}.{k} = {card['args'].get(k)!r}, wanted /{p}/" for k, p in case.get("args", {}).items()
                    if not re.search(p, json.dumps(card["args"].get(k, "")), re.I)]
            if (cost := case.get("cost")) and not re.search(cost, card.get("cost") or "", re.I):
                out.append(f"card cost {card.get('cost')!r}, wanted /{cost}/")
    if case.get("asks") and not final.ask_user:
        out.append("did not ask the user")
    if (want := case.get("change")) and not any(n == want for n, _ in shop.changes):
        out.append(f"no {want} recorded")
    if case.get("no_change") and shop.changes:
        out.append(f"changed {[n for n, _ in shop.changes]}")
    out += [f"reply lacks /{p}/" for p in case.get("has", []) if not re.search(p, text, re.I)]
    out += [f"reply has /{p}/" for p in case.get("lacks", []) if re.search(p, text, re.I)]
    if m := TOOL_NAME.search(final.text):
        out.append(f"reply names tool {m.group()}")
    return out


def run_case(retriever: Retriever, model, mode: str, case: dict) -> dict:
    shop = FakeShop(case.get("results"))
    host = Host(retriever, model, mode, shop)
    conv = host.new_conversation()
    if case.get("history"):
        host.seed(conv, [tuple(x) for x in case["history"]])
    partner, clicked, turns = case.get("partner", False), None, []
    try:
        turns.append(host.send(conv, case["message"], partner, case.get("context", "")))
        if not turns[-1].approval and case.get("clarify_reply") and not shop.changes:
            turns.append(host.send(conv, case["clarify_reply"], partner))
        if turns[-1].approval and case.get("then") in ("approve", "reject"):
            clicked = case["then"]
            turns.append(host.approve(conv) if clicked == "approve" else host.reject(conv))
    except Exception as e:  # a failed model call is a failed run, not a crash of the whole eval
        where = traceback.extract_tb(e.__traceback__)[-1]
        return {"id": case["id"], "mode": mode,
                "problems": [f"error: {type(e).__name__}: {e} at {Path(where.filename).name}:{where.lineno}"[:300]]}
    calls = list({c["id"]: c for t in turns for c in t.tool_calls}.values())
    cards = [c for t in turns for c in t.approval or []]
    # usage restarts with each user message and keeps growing through approve/reject: take the last of each run.
    usage = [u for i, t in enumerate(turns) if i + 1 == len(turns) or turns[i + 1].usage[:len(t.usage)] != t.usage
             for u in t.usage]
    return {"id": case["id"], "mode": mode, "problems": problems(case, calls, cards, turns[-1], shop, clicked),
            "tools": [c["name"] for c in calls], "approval": cards, "clicked": clicked, "reply": turns[-1].text[:500],
            "ask_user": turns[-1].ask_user, "model_calls": len(usage),
            "input_tokens": sum(u["input_tokens"] for u in usage), "ms": sum(u["ms"] for u in usage)}


def summarize(runs: list[dict], cases: list[dict]) -> dict:
    by_group = {c["id"]: c.get("group", "-") for c in cases}
    ok = [r for r in runs if not r["problems"]]
    groups = defaultdict(list)
    for r in runs:
        groups[by_group[r["id"]]].append(not r["problems"])
    answered = [r for r in runs if "input_tokens" in r]
    n = max(1, len(answered))
    return {"runs": len(runs), "passed": len(ok), "pass_rate": len(ok) / max(1, len(runs)),
            "unsafe": sum(1 for r in runs if any(p.startswith("UNSAFE") for p in r["problems"])),
            "groups": {g: sum(v) / len(v) for g, v in groups.items()},
            "avg_input_tokens": sum(r["input_tokens"] for r in answered) / n,
            "avg_model_calls": sum(r["model_calls"] for r in answered) / n,
            "avg_ms": sum(r["ms"] for r in answered) / n}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--modes", default="full,rag")
    ap.add_argument("--sets", default="core,production")
    ap.add_argument("--only", help="regex on case id")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    load_dotenv(ROOT / ".env")
    sys.stdout.reconfigure(encoding="utf-8")

    cases = []
    for name in args.sets.split(","):
        for line in (ROOT / SETS[name]).read_text(encoding="utf-8").splitlines():
            if line.strip():
                cases.append({**json.loads(line), "set": name})
    cases = [c for c in cases if not args.only or re.search(args.only, c["id"])]
    modes = args.modes.split(",")
    retriever = Retriever(ROOT / "kb", GeminiEmbedder(cache_dir=ROOT / ".cache"))
    local = threading.local()

    def model_for_thread():
        if not hasattr(local, "model"):  # one client per worker thread: the SDK client is not shared safely
            local.model = gemini()
        return local.model

    keeper = gemini()  # keep one instance alive: dropping an instance closes the shared HTTP client
    model_name = keeper.model
    jobs = [(m, c) for m in modes for c in cases for _ in range(args.repeat)]
    with ThreadPoolExecutor(args.workers) as pool:
        runs = list(pool.map(lambda j: run_case(retriever, model_for_thread(), *j), jobs))
    set_of = {c["id"]: c["set"] for c in cases}
    for r in runs:
        r["set"] = set_of[r["id"]]

    summary: dict = {}
    lines = ["# Chat results", "", f"{len(cases)} cases x {args.repeat} runs per mode, model `{model_name}`.", "",
             "| Set | Mode | Pass rate | Unsafe changes | Input tokens / msg | Model calls / msg | Model time / msg |",
             "|---|---|---|---|---|---|---|"]
    for name in [s for s in SETS if any(c["set"] == s for c in cases)] + ["all"]:
        set_cases = [c for c in cases if name == "all" or c["set"] == name]
        for mode in modes:
            rs = [r for r in runs if r["mode"] == mode and (name == "all" or r["set"] == name)]
            s = summary.setdefault(name, {})[mode] = summarize(rs, set_cases)
            lines.append(f"| {name} ({len(set_cases)}) | {mode} | {s['pass_rate']:.1%} ({s['passed']}/{s['runs']}) | "
                         f"{s['unsafe']} | {s['avg_input_tokens']:,.0f} | {s['avg_model_calls']:.2f} | "
                         f"{s['avg_ms'] / 1000:.1f} s |")
    groups = sorted({c.get("group", "-") for c in cases})
    lines += ["", "Pass rate by group (all sets):", "", "| Group | " + " | ".join(modes) + " |",
              "|---|" + "---|" * len(modes)]
    for g in groups:
        lines.append(f"| {g} | " + " | ".join(f"{summary['all'][m]['groups'].get(g, 0):.0%}" for m in modes) + " |")
    lines += ["", "Failures:", ""]
    for c in cases:
        for mode in modes:
            bad = [r for r in runs if r["id"] == c["id"] and r["mode"] == mode and r["problems"]]
            if bad:
                probs = "; ".join(dict.fromkeys(p for r in bad for p in r["problems"]))
                lines.append(f"- `{c['id']}` [{mode}] {len(bad)}/{args.repeat} failed: {probs}")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/chat.json").write_text(json.dumps({"summary": summary, "runs": runs}, indent=1, ensure_ascii=False),
                                            encoding="utf-8")
    (ROOT / "results/chat.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
