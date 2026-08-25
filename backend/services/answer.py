from typing import Dict, List
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
)
from config import settings
from services import metrics_log

client = AsyncOpenAI(
    api_key=settings.openrouter_api_key,
    base_url=settings.openrouter_base_url,
)


class LLMUnavailableError(Exception):
    """Raised when the LLM provider can't be reached, rejects the request,
    or times out. Caught by the /search/query route and turned into a
    clean HTTP 502/401, instead of an unhandled 500."""

SYSTEM_PROMPT = (
    """
    You are an Internal knowledge assistant. 
    Answer the question using only the provided context snippets.
    If the answer isn't in the context, reply that you do not have enough information
    Be concise
    """
)


async def generate_answer(question: str, matches: List[Dict]) -> str:
    if not matches:
        return "Sorry, couldn't find relevant information"
    
    context = "\n\n".join(f"[Source: {m["doc_name"]}]\n{m['text']}" for m in matches)

    if not settings.openrouter_api_key:
        metrics_log.log_error("llm_missing_api_key", detail="OPENROUTER_API_KEY is not set")
        raise LLMUnavailableError("LLM provider is not configured (missing API key)")

    try:
        response = await client.chat.completions.create(
            model=settings.chat_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
            ],
            temperature=0.2,
            timeout=20.0,
        )
    except AuthenticationError as e:
        metrics_log.log_error("llm_auth_failure", detail=str(e))
        raise LLMUnavailableError("LLM provider rejected the API key") from e
    except APITimeoutError as e:
        metrics_log.log_error("llm_timeout", detail=str(e))
        raise LLMUnavailableError("LLM provider timed out") from e
    except APIConnectionError as e:
        metrics_log.log_error("llm_connection_error", detail=str(e))
        raise LLMUnavailableError("Could not reach the LLM provider") from e
    except APIStatusError as e:
        metrics_log.log_error("llm_provider_error", detail=f"status={e.status_code} {e.message}")
        raise LLMUnavailableError(f"LLM provider returned an error (status {e.status_code})") from e

    return response.choices[0].message.content.strip()