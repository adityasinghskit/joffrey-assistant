"""Joffrey's agent graph (LangGraph).

    START ─► retrieve ─► agent ──(reply or ask_user)──► END
                           ▲  │
                           │  ▼ tool calls
                          tools ── search_help_docs: runs here, on the KB
                                └─ account tools: interrupt() ─► the host runs them ─► resume

- ``retrieve`` puts the docs in the system prompt: the top-k retrieved chunks (``kb_mode="rag"``) or the
  whole KB (``kb_mode="full"``, stage 0), so both stages run through the same agent and can be compared.
- The graph never runs an account tool. It pauses with the calls; the host executes them with the user's
  real permissions and resumes the graph with the results. That keeps credentials and side effects in
  one place, and a checkpointer makes the pause survive restarts.
- ``tools`` runs again from its start on resume, so nothing with a cost or side effect may come before
  ``interrupt()``. The docs search sits after it.
"""
from __future__ import annotations

import json
import time
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import interrupt

from joffrey.agent.prompt import system_prompt
from joffrey.agent.tools import ASK_USER, HOST_TOOLS, PARTNER_TOOLS, SEARCH_DOCS, TOOLS
from joffrey.kb.retriever import Retriever, SearchParams, render

KbMode = Literal["rag", "full"]


class State(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    partner: bool
    system: str
    docs_used: list[str]
    usage: list[dict[str, Any]]   # one entry per model call in this turn


def asks_user(m: AIMessage) -> bool:
    return any(c["name"] == ASK_USER for c in m.tool_calls)


def build_graph(retriever: Retriever, model: BaseChatModel, checkpointer: BaseCheckpointSaver,
                kb_mode: KbMode = "rag", params: SearchParams = SearchParams()):
    overview = "\n\n".join(retriever.pinned.values())
    seller = model.bind_tools(TOOLS)
    partner = model.bind_tools(TOOLS + PARTNER_TOOLS)  # partner tools only in partner sessions

    def retrieve(state: State) -> dict:
        question = next(m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)).text
        if kb_mode == "full":
            return {"system": system_prompt(overview, retriever.full_kb(state.get("partner", False))),
                    "docs_used": ["*"], "usage": []}
        hits = retriever.search(question, [], state.get("partner", False), params)
        return {"system": system_prompt(overview, render(hits)), "docs_used": [h.chunk.id for h in hits],
                "usage": []}

    def agent(state: State) -> dict:
        started = time.monotonic()
        bound = partner if state.get("partner") else seller
        reply = bound.invoke([SystemMessage(state["system"]), *state["messages"]])
        u = reply.usage_metadata or {}
        return {"messages": [reply], "usage": [*state.get("usage", []), {
            "input_tokens": u.get("input_tokens", 0), "output_tokens": u.get("output_tokens", 0),
            "ms": int((time.monotonic() - started) * 1000)}]}

    def route(state: State) -> str:
        last = state["messages"][-1]
        return "tools" if last.tool_calls and not asks_user(last) else END

    def tools(state: State) -> dict:
        calls = state["messages"][-1].tool_calls
        host_calls = [{"id": c["id"], "name": c["name"], "args": c["args"]} for c in calls if c["name"] in HOST_TOOLS]
        results: dict[str, Any] = interrupt(host_calls) if host_calls else {}   # pause: the host runs these
        out = []
        for c in calls:
            if c["name"] == SEARCH_DOCS:
                hits = retriever.search(c["args"].get("query", ""), [], state.get("partner", False), params)
                content: Any = render(hits) or "No matching docs."
            elif c["name"] in HOST_TOOLS:
                content = results.get(c["id"], {"error": "no result"})
            else:
                content = {"error": f"unknown tool {c['name']}"}
            out.append(ToolMessage(tool_call_id=c["id"], name=c["name"],
                                   content=content if isinstance(content, str) else json.dumps(content)))
        return {"messages": out}

    g = StateGraph(State)
    g.add_node("retrieve", retrieve)
    g.add_node("agent", agent)
    g.add_node("tools", tools)
    g.add_edge(START, "retrieve")
    g.add_edge("retrieve", "agent")
    g.add_conditional_edges("agent", route, ["tools", END])
    g.add_edge("tools", "agent")
    return g.compile(checkpointer=checkpointer)
