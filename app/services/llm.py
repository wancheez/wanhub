"""Подключение к Anthropic или к совместимому Messages API DeepSeek."""

from functools import cache

from anthropic import Anthropic, AsyncAnthropic, Omit, omit
from anthropic.types import ThinkingConfigDisabledParam

from app.core.config import CHAT_MODEL, DEEPSEEK_API_KEY, USE_DEEPSEEK

PROVIDER_NAME = "DeepSeek" if USE_DEEPSEEK else "Anthropic"
DEEPSEEK_BASE_URL = "https://api.deepseek.com/anthropic"

# DeepSeek включает thinking по умолчанию. При коротких ответах он расходует
# лимит max_tokens, который сервисы рассчитывают на сам ответ.
THINKING: ThinkingConfigDisabledParam | Omit = {"type": "disabled"} if USE_DEEPSEEK else omit


class LLMConfigurationError(RuntimeError):
    """Ключ выбранного провайдера отсутствует."""


def model_for(claude_model: str) -> str:
    return CHAT_MODEL if USE_DEEPSEEK else claude_model


def _client[Client: (Anthropic, AsyncAnthropic)](client_type: type[Client]) -> Client:
    if USE_DEEPSEEK:
        if not DEEPSEEK_API_KEY:
            raise LLMConfigurationError("DEEPSEEK_API_KEY is missing")
        client = client_type(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
        # SDK подхватывает ANTHROPIC_AUTH_TOKEN даже при переданном api_key.
        client.auth_token = None
        return client
    return client_type()


@cache
def get_async_client() -> AsyncAnthropic:
    return _client(AsyncAnthropic)


@cache
def get_sync_client() -> Anthropic:
    return _client(Anthropic)
