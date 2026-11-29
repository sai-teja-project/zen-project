import pytest
from zen.providers.base import ProviderConfigError
from zen.providers.hygiene import check_alias

CFG = {"provider": "openai_compat", "params": {"provider": {"order": ["deepinfra/fp8"], "allow_fallbacks": False}}}


def test_deepseek_alias_on_integrity_hold(monkeypatch):
    monkeypatch.delenv("ZEN_DEEPSEEK_CANARY_ONLY", raising=False)
    for prof in ("litellm-deepseek-v4.1-flash-panel", "litellm-deepseek-v4.1-flash-customer", "candidate-x"):
        with pytest.raises(ProviderConfigError, match="integrity hold"):
            check_alias(prof, CFG, "deepseek-v4.1-flash-or")


def test_deepseek_canary_only(monkeypatch):
    monkeypatch.setenv("ZEN_DEEPSEEK_CANARY_ONLY", "1")
    check_alias("litellm-deepseek-v4.1-flash-panel", CFG, "deepseek-v4.1-flash-or")
