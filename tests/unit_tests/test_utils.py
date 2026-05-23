import pytest

from src.agent import utils


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list:
    recorded: list = []

    def fake_init_chat_model(model: str, **kwargs: object) -> str:
        recorded.append((model, kwargs))
        return "model"

    monkeypatch.setattr(utils, "init_chat_model", fake_init_chat_model)
    return recorded


def test_load_chat_model_with_provider(calls: list) -> None:
    utils.load_chat_model("openai/gpt-4o-mini")
    assert calls == [("gpt-4o-mini", {"model_provider": "openai"})]


def test_load_chat_model_keeps_slashes_in_model_name(calls: list) -> None:
    utils.load_chat_model("fireworks/accounts/fireworks/models/llama")
    assert calls == [
        ("accounts/fireworks/models/llama", {"model_provider": "fireworks"})
    ]


def test_load_chat_model_without_provider_infers_it(calls: list) -> None:
    utils.load_chat_model("gpt-4o-mini")
    assert calls == [("gpt-4o-mini", {})]
