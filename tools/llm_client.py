from __future__ import annotations

from config.settings import get_settings


def generate_with_openai_or_local(prompt: str) -> dict[str, str | bool]:
    settings = get_settings()
    if settings.openai_api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=settings.openai_api_key, timeout=30, max_retries=1)
            response = client.chat.completions.create(
                model=settings.agent_model,
                messages=[
                    {"role": "system", "content": "You are a careful financial research analyst. Ground claims in supplied evidence."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
            )
            return {"ok": True, "provider": "openai", "text": response.choices[0].message.content or ""}
        except Exception as exc:
            return {"ok": False, "provider": "local_fallback", "text": _local_response(prompt, str(exc))}
    return {"ok": True, "provider": "local_fallback", "text": _local_response(prompt)}


def _local_response(prompt: str, error: str | None = None) -> str:
    prefix = "Local fallback narrative generated without an LLM API call."
    if error:
        prefix += " OpenAI unavailable."
    evidence = prompt[:1800].strip()
    return f"{prefix}\n\nKey evidence supplied to the agent:\n\n{evidence}"

