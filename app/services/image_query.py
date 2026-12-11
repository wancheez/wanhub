import logging
import time

from app.prompts import load as load_prompt
from app.services.llm import THINKING, get_async_client, model_for
from app.services.llm_usage import log_usage

log = logging.getLogger("app")

REWRITE_MODEL = "claude-haiku-4-5"
REWRITE_MAX_TOKENS = 60

SYSTEM_PROMPT = load_prompt("image_query_rewrite")


async def rewrite_query(user_text: str, fallback: str) -> str:
    """Ask the LLM to convert `user_text` into a clean search query.

    Returns `fallback` on any failure — the skill still runs, just with a
    less-clean query.
    """
    if not user_text.strip():
        return fallback

    try:
        client = get_async_client()
        t_start = time.monotonic()
        async with client.messages.stream(
            model=model_for(REWRITE_MODEL),
            max_tokens=REWRITE_MAX_TOKENS,
            thinking=THINKING,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_text}],
        ) as stream:
            response = await stream.get_final_message()
        log_usage("image_query", response, time.monotonic() - t_start)
    except Exception:
        log.exception("rewrite_query failed for %r — using fallback", user_text)
        return fallback

    text = "".join(b.text for b in response.content if b.type == "text").strip()
    # Strip any quotes/period the model might have added despite instructions.
    text = text.strip(" \"'«»`.\n")
    return text or fallback
