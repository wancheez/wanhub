import asyncio

import pytest

from app.services import llm


@pytest.fixture
def deepseek(monkeypatch: pytest.MonkeyPatch):
    llm.get_async_client.cache_clear()
    llm.get_sync_client.cache_clear()
    monkeypatch.setattr(llm, "USE_DEEPSEEK", True)
    monkeypatch.setattr(llm, "DEEPSEEK_API_KEY", "deepseek-test-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "anthropic-test-key")
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "anthropic-test-token")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://anthropic.example")
    yield
    llm.get_async_client.cache_clear()
    llm.get_sync_client.cache_clear()


def test_deepseek_clients_only_use_deepseek_credentials(deepseek) -> None:
    sync_client = llm.get_sync_client()
    async_client = llm.get_async_client()
    try:
        for client in (sync_client, async_client):
            assert str(client.base_url) == "https://api.deepseek.com/anthropic/"
            assert client.auth_headers == {"X-Api-Key": "deepseek-test-key"}
    finally:
        sync_client.close()
        asyncio.run(async_client.close())


def test_deepseek_key_is_required_even_with_anthropic_credentials(deepseek, monkeypatch) -> None:
    monkeypatch.setattr(llm, "DEEPSEEK_API_KEY", "")
    for get_client in (llm.get_async_client, llm.get_sync_client):
        with pytest.raises(llm.LLMConfigurationError, match="DEEPSEEK_API_KEY"):
            get_client()
