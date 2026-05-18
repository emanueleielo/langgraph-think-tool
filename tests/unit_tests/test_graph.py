import sys
from datetime import datetime, timezone
from typing import Any, Iterator

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from src.agent.graph import format_system_prompt, graph, route_model_output
from src.agent.state import State

# `src.agent` re-exports the compiled graph as `graph`, which shadows the
# submodule attribute, so fetch the module object explicitly.
graph_module = sys.modules["src.agent.graph"]

NOW = datetime(2025, 1, 2, 3, 4, 5, tzinfo=timezone.utc)


def test_format_system_prompt_fills_system_time() -> None:
    assert format_system_prompt("t={system_time}", NOW) == f"t={NOW.isoformat()}"


def test_format_system_prompt_allows_literal_braces() -> None:
    template = 'Answer as JSON like {"answer": "..."}. Time: {system_time}'
    assert format_system_prompt(template, NOW) == (
        f'Answer as JSON like {{"answer": "..."}}. Time: {NOW.isoformat()}'
    )


def test_format_system_prompt_without_placeholder() -> None:
    assert format_system_prompt("You are a helpful AI assistant.", NOW) == (
        "You are a helpful AI assistant."
    )


# --- End-to-end graph behaviour with a fake chat model -----------------------


class ToolCallingFakeModel(GenericFakeChatModel):
    """Fake chat model that accepts bind_tools and records the prompts."""

    seen: list = []

    def bind_tools(self, tools: Any, **kwargs: Any) -> "ToolCallingFakeModel":
        return self

    async def ainvoke(self, input: Any, config: Any = None, **kwargs: Any) -> Any:  # type: ignore[override]
        self.seen.append(input)
        return await super().ainvoke(input, config, **kwargs)


def _use_model(monkeypatch: pytest.MonkeyPatch, messages: Iterator[AIMessage]) -> ToolCallingFakeModel:
    model = ToolCallingFakeModel(messages=messages)
    model.seen = []
    monkeypatch.setattr(graph_module, "load_chat_model", lambda name: model)
    return model


async def test_graph_runs_think_tool_then_answers(monkeypatch: pytest.MonkeyPatch) -> None:
    model = _use_model(
        monkeypatch,
        iter(
            [
                AIMessage(
                    content="",
                    tool_calls=[
                        {"name": "think", "args": {"thought": "plan it"}, "id": "c1"}
                    ],
                ),
                AIMessage(content="final answer"),
            ]
        ),
    )

    res = await graph.ainvoke(
        {"messages": [HumanMessage(content="hi")]},
        {"configurable": {"system_prompt": "sys {system_time}"}},
    )

    messages = res["messages"]
    tool_msgs = [m for m in messages if isinstance(m, ToolMessage)]
    assert [m.content for m in tool_msgs] == ["plan it"]
    assert messages[-1].content == "final answer"
    # The system prompt is prepended to every model call.
    first_prompt = model.seen[0]
    assert first_prompt[0]["role"] == "system"
    assert first_prompt[0]["content"].startswith("sys ")


async def test_graph_stops_gracefully_at_recursion_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    def always_call_tool() -> Iterator[AIMessage]:
        # Fresh messages each time: add_messages merges messages by id.
        while True:
            yield AIMessage(
                content="",
                tool_calls=[{"name": "think", "args": {"thought": "again"}, "id": "c"}],
            )

    _use_model(monkeypatch, always_call_tool())

    res = await graph.ainvoke(
        {"messages": [HumanMessage(content="hi")]}, {"recursion_limit": 4}
    )

    assert "could not find an answer" in res["messages"][-1].content


def test_route_model_output() -> None:
    assert route_model_output(State(messages=[AIMessage(content="done")])) == "__end__"
    with_call = AIMessage(
        content="", tool_calls=[{"name": "think", "args": {"thought": "x"}, "id": "1"}]
    )
    assert route_model_output(State(messages=[with_call])) == "tools"
    with pytest.raises(ValueError):
        route_model_output(State(messages=[HumanMessage(content="hi")]))
