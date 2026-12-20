import pytest

from app.llm import DEFAULT_MODELS, build_provider
from app.llm.anthropic_provider import AnthropicProvider
from app.llm.google_provider import GoogleProvider
from app.llm.openai_provider import OpenAIProvider
from app.llm.pricing import estimate_cost
from app.llm.prompts import build_explanation_prompt


def test_registry_builds_each_provider():
    assert isinstance(build_provider("anthropic", "k"), AnthropicProvider)
    assert isinstance(build_provider("openai", "k"), OpenAIProvider)
    assert isinstance(build_provider("google", "k"), GoogleProvider)


def test_default_models():
    assert DEFAULT_MODELS["anthropic"] == "claude-opus-4-8"
    assert DEFAULT_MODELS["openai"] == "gpt-4o-mini"
    assert DEFAULT_MODELS["google"] == "gemini-1.5-flash"


def test_unknown_provider_raises():
    with pytest.raises(ValueError):
        build_provider("mistral", "k")


def test_missing_key_raises():
    with pytest.raises(ValueError):
        build_provider("anthropic", "")


def test_estimate_cost_known_and_unknown_model():
    # claude-opus-4-8 = $5/$25 per MTok
    assert estimate_cost("anthropic", "claude-opus-4-8", 1_000_000, 0) == pytest.approx(5.0)
    assert estimate_cost("anthropic", "claude-opus-4-8", 0, 1_000_000) == pytest.approx(25.0)
    # unknown model → provider default, still returns a positive number
    assert estimate_cost("openai", "some-future-model", 1_000_000, 0) > 0


def test_prompt_includes_term_and_context():
    p = build_explanation_prompt("attention", "The attention mechanism...", "A Paper")
    assert "attention" in p
    assert "A Paper" in p
    assert "SURROUNDING CONTEXT" in p
