from src.agent.configuration import Configuration


def test_configuration_empty() -> None:
    Configuration.from_runnable_config({})


def test_configuration_ignores_unknown_keys() -> None:
    config = Configuration.from_runnable_config(
        {"configurable": {"model": "anthropic/claude-x", "unknown": 1}}
    )
    assert config.model == "anthropic/claude-x"
