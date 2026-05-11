from langchain_core.utils.function_calling import convert_to_openai_tool

from src.agent.tools import TOOLS, think


def test_think_returns_thought_unchanged() -> None:
    assert think("check the refund policy first") == "check the refund policy first"


def test_think_tool_schema_exposes_only_thought() -> None:
    schema = convert_to_openai_tool(think)["function"]
    assert schema["name"] == "think"
    assert list(schema["parameters"]["properties"]) == ["thought"]
    assert schema["parameters"]["properties"]["thought"]["description"]
    # The description is sent to the model and must not promise behaviour the
    # tool does not have (it returns only the new thought, not a log).
    assert "full log" not in schema["description"]


def test_tools_registered() -> None:
    assert [getattr(t, "__name__", None) for t in TOOLS] == ["search", "think"]


async def test_search_uses_configured_max_results(monkeypatch) -> None:
    import src.agent.tools as tools

    calls: list = []

    class FakeTavily:
        def __init__(self, *, max_results: int) -> None:
            calls.append(("init", max_results))

        async def ainvoke(self, payload: dict) -> dict:
            calls.append(("ainvoke", payload))
            return {"query": payload["query"], "results": []}

    monkeypatch.setattr(tools, "TavilySearch", FakeTavily)
    result = await tools.search(
        "langgraph", config={"configurable": {"max_search_results": 3}}
    )
    assert result == {"query": "langgraph", "results": []}
    assert calls == [("init", 3), ("ainvoke", {"query": "langgraph"})]
