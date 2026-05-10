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
