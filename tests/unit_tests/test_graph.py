from datetime import datetime, timezone

from src.agent.graph import format_system_prompt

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
