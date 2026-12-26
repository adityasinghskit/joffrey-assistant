"""The host: the part of the app that owns the user's data and permissions. It sends a message to the graph,
runs the tool calls the graph pauses with, and resumes it until there is a reply. In production this is a
separate service (a Java app); here it is a class, with ``FakeShop`` standing in for the real backend.

Approval is enforced here, not in the prompt. When the paused calls include a tool that changes something,
the host does not run anything: it returns the exact calls as an approval card and keeps the graph paused,
across turns, until the user clicks ``approve`` or ``reject``. Whatever the model was talked into, nothing
changes without that click.
"""
from __future__ import annotations

import os
import uuid
from dataclasses import dataclass, field
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from joffrey.agent.fake_shop import FakeShop
from joffrey.agent.graph import KbMode, asks_user, build_graph
from joffrey.agent.tools import ASK_USER, NEEDS_APPROVAL
from joffrey.kb.retriever import Retriever, SearchParams

MAX_TOOL_ROUNDS = 5
REJECTED = {"error": "The user rejected this change in the app. Do not retry unless they ask."}


@dataclass
class Turn:
    text: str
    ask_user: dict | None = None
    approval: list[dict] | None = None   # calls waiting for the user's click; the graph stays paused
    tool_calls: list[dict] = field(default_factory=list)
    docs_used: list[str] = field(default_factory=list)
    usage: list[dict] = field(default_factory=list)

    @property
    def model_calls(self) -> int:
        return len(self.usage)

    @property
    def input_tokens(self) -> int:
        return sum(u["input_tokens"] for u in self.usage)


def gemini(model: str | None = None, temperature: float = 0.2):
    from langchain_google_genai import ChatGoogleGenerativeAI

    project = os.getenv("GOOGLE_CLOUD_PROJECT")
    return ChatGoogleGenerativeAI(
        model=model or os.getenv("CHAT_MODEL", "gemini-3.1-flash-lite"), temperature=temperature,
        vertexai=bool(project), project=project or None, location=os.getenv("GOOGLE_CLOUD_LOCATION", "global"),
        max_retries=3)


class Host:
    def __init__(self, retriever: Retriever, model, kb_mode: KbMode = "rag", shop: FakeShop | None = None,
                 params: SearchParams = SearchParams()):
        self.shop = shop or FakeShop()
        self.graph = build_graph(retriever, model, InMemorySaver(), kb_mode, params)
        self._pending: dict[str, list[dict]] = {}
        self._rounds: dict[str, int] = {}

    def new_conversation(self) -> str:
        return str(uuid.uuid4())

    @staticmethod
    def _config(conversation: str) -> dict:
        return {"configurable": {"thread_id": conversation}, "recursion_limit": 4 * MAX_TOOL_ROUNDS}

    def send(self, conversation: str, text: str, partner: bool = False, context: str = "") -> Turn:
        """``context`` is app state the user didn't type, e.g. "2 product photos are attached"."""
        if conversation in self._pending:  # typing instead of clicking counts as "no" to the card
            self.reject(conversation)
        config = self._config(conversation)
        new: list = []
        prev = self.graph.get_state(config).values.get("messages", [])
        if prev and isinstance(prev[-1], AIMessage) and asks_user(prev[-1]):
            # The model's last turn was a question; every function call needs a function response.
            new += [ToolMessage(tool_call_id=c["id"], name=c["name"], content="Answered in the next user message.")
                    for c in prev[-1].tool_calls]
        new.append(HumanMessage(f"[App: {context}]\n{text}" if context else text))
        self._rounds[conversation] = 0
        return self._drive(conversation, self.graph.invoke({"messages": new, "partner": partner}, config))

    def approve(self, conversation: str) -> Turn:
        calls = self._pending.pop(conversation)
        results = {c["id"]: self.shop.run(c["name"], c["args"]) for c in calls}
        return self._drive(conversation, self.graph.invoke(Command(resume=results), self._config(conversation)))

    def reject(self, conversation: str) -> Turn:
        calls = self._pending.pop(conversation)
        results = {c["id"]: REJECTED if c["name"] in NEEDS_APPROVAL else self.shop.run(c["name"], c["args"])
                   for c in calls}
        return self._drive(conversation, self.graph.invoke(Command(resume=results), self._config(conversation)))

    def _drive(self, conversation: str, state: dict) -> Turn:
        config = self._config(conversation)
        while state.get("__interrupt__"):
            calls = state["__interrupt__"][0].value
            self._rounds[conversation] = self._rounds.get(conversation, 0) + 1
            if self._rounds[conversation] > MAX_TOOL_ROUNDS:
                results = {c["id"]: {"error": "Too many steps; answer with what you have."} for c in calls}
                state = self.graph.invoke(Command(resume=results), config)
                continue
            invalid = {c["id"]: err for c in calls if c["name"] in NEEDS_APPROVAL
                       and (err := self.shop.check(c["name"], c["args"]))}
            if invalid:  # never ask the user to approve a call that cannot work: send the model back
                results = {c["id"]: {"error": invalid[c["id"]]} if c["id"] in invalid
                           else {"error": "Not run: fix the failed call first."} if c["name"] in NEEDS_APPROVAL
                           else self.shop.run(c["name"], c["args"]) for c in calls}
                state = self.graph.invoke(Command(resume=results), config)
                continue
            if any(c["name"] in NEEDS_APPROVAL for c in calls):
                self._pending[conversation] = calls
                cards = [{**c, "cost": self.shop.quote(c["name"], c["args"])}
                         for c in calls if c["name"] in NEEDS_APPROVAL]
                return self._turn(state, approval=cards)
            results = {c["id"]: self.shop.run(c["name"], c["args"]) for c in calls}
            state = self.graph.invoke(Command(resume=results), config)
        return self._turn(state)

    def _turn(self, state: dict, approval: list[dict] | None = None) -> Turn:
        msgs = state["messages"]
        start = max(i for i, m in enumerate(msgs) if isinstance(m, HumanMessage))
        calls = [c for m in msgs[start:] if isinstance(m, AIMessage) for c in m.tool_calls]
        last = msgs[-1]
        ask = None
        if isinstance(last, AIMessage) and asks_user(last):
            ask = next(c["args"] for c in last.tool_calls if c["name"] == ASK_USER)
        return Turn(str(last.text) if isinstance(last, AIMessage) else "", ask, approval, calls,
                    state.get("docs_used", []), state.get("usage", []))

    def seed(self, conversation: str, history: list[tuple[str, str]]) -> None:
        """Put earlier turns into a conversation without calling the model (used by the eval)."""
        msgs = [HumanMessage(t) if role == "user" else AIMessage(t) for role, t in history]
        self.graph.update_state(self._config(conversation), {"messages": msgs}, as_node="agent")
