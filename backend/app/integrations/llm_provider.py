from dataclasses import dataclass
from typing import Any, Protocol
import json

import httpx

from app.core.config import Settings


@dataclass
class LLMGenerationResult:
    """Envelope returned by an LLM provider adapter."""

    provider: str
    status: str  # live | unconfigured | error
    content: dict[str, Any] | None = None
    warning: str | None = None


class LLMProvider(Protocol):
    """Port interface for structured JSON synthesis via an LLM."""

    async def generate_json(
        self, *, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult: ...


def _parse_json_result(provider: str, raw: object) -> LLMGenerationResult:
    if not isinstance(raw, str) or not raw.strip():
        return LLMGenerationResult(
            provider=provider,
            status="error",
            warning=f"{provider} returned an empty structured response.",
        )

    text = raw.strip()
    if text.startswith("```") and text.endswith("```"):
        text = text[3:-3].strip()
        if text[:4].lower() == "json":
            text = text[4:].lstrip()

    try:
        content = json.loads(text)
    except json.JSONDecodeError:
        return LLMGenerationResult(
            provider=provider,
            status="error",
            warning=f"{provider} returned malformed JSON.",
        )

    if not isinstance(content, dict):
        return LLMGenerationResult(
            provider=provider,
            status="error",
            warning=f"{provider} returned JSON that was not an object.",
        )

    return LLMGenerationResult(
        provider=provider.lower(), status="live", content=content
    )


def _provider_request_failure(
    provider: str, exc: httpx.HTTPError
) -> LLMGenerationResult:
    if isinstance(exc, httpx.HTTPStatusError):
        status_code = exc.response.status_code
        if status_code == 429:
            message = f"{provider} rate limit exceeded (HTTP 429)."
        else:
            message = f"{provider} request failed (HTTP {status_code})."
    elif isinstance(exc, httpx.TimeoutException):
        message = f"{provider} request timed out."
    else:
        message = f"{provider} network request failed."
    return LLMGenerationResult(provider=provider, status="error", warning=message)


class DefaultLLMProvider:
    """Multi-provider LLM adapter supporting OpenRouter, OpenAI, Gemini, and Anthropic."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def generate_json(
        self, *, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        """Generate structured JSON using the first configured LLM provider."""
        preferred = (self._settings.default_ai_provider or "").strip().lower()
        if preferred:
            configured_providers = {
                "openrouter": self._settings.openrouter_api_key,
                "openai": self._settings.openai_api_key,
                "gemini": self._settings.gemini_api_key,
                "anthropic": self._settings.anthropic_api_key,
            }
            if preferred not in configured_providers:
                return LLMGenerationResult(
                    provider=preferred,
                    status="error",
                    warning=f"Unsupported DEFAULT_AI_PROVIDER: {preferred}.",
                )
            if not configured_providers[preferred]:
                return LLMGenerationResult(
                    provider=preferred,
                    status="unconfigured",
                    warning=f"DEFAULT_AI_PROVIDER is {preferred}, but its API key is not configured.",
                )
            if preferred == "openrouter":
                return await self._call_openrouter(system_prompt, user_prompt)
            if preferred == "openai":
                return await self._call_openai(system_prompt, user_prompt)
            if preferred == "gemini":
                return await self._call_gemini(system_prompt, user_prompt)
            return await self._call_anthropic(system_prompt, user_prompt)

        if self._settings.openai_api_key:
            return await self._call_openai(system_prompt, user_prompt)
        if self._settings.gemini_api_key:
            return await self._call_gemini(system_prompt, user_prompt)
        if self._settings.anthropic_api_key:
            return await self._call_anthropic(system_prompt, user_prompt)
        if self._settings.openrouter_api_key:
            return await self._call_openrouter(system_prompt, user_prompt)
        return LLMGenerationResult(
            provider="llm",
            status="unconfigured",
            warning=(
                "Set OPENROUTER_API_KEY, OPENAI_API_KEY, GEMINI_API_KEY, or ANTHROPIC_API_KEY for LLM-enriched "
                "validation reasoning; using deterministic rule-based baseline."
            ),
        )

    async def _call_openrouter(
        self, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds * 2
            ) as client:
                resp = await client.post(
                    f"{self._settings.openrouter_base_url.rstrip('/')}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._settings.openrouter_api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "http://localhost",
                        "X-Title": "Startpilot",
                    },
                    json={
                        "model": self._settings.openrouter_model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.2,
                    },
                )
                resp.raise_for_status()
                response_data = resp.json()
            raw = (
                response_data.get("choices", [{}])[0]
                .get("message", {})
                .get("content")
                if isinstance(response_data, dict)
                else None
            )
            return _parse_json_result("OpenRouter", raw)
        except httpx.HTTPError as exc:
            return _provider_request_failure("OpenRouter", exc)
        except (IndexError, KeyError, TypeError, ValueError):
            return LLMGenerationResult(
                provider="openrouter",
                status="error",
                warning="OpenRouter returned an invalid response structure.",
            )

    async def _call_openai(
        self, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds * 2
            ) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._settings.openai_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self._settings.openai_model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.2,
                    },
                )
                resp.raise_for_status()
                response_data = resp.json()
            raw = (
                response_data.get("choices", [{}])[0]
                .get("message", {})
                .get("content")
                if isinstance(response_data, dict)
                else None
            )
            return _parse_json_result("OpenAI", raw)
        except httpx.HTTPError as exc:
            return _provider_request_failure("OpenAI", exc)
        except (IndexError, KeyError, TypeError, ValueError):
            return LLMGenerationResult(
                provider="openai",
                status="error",
                warning="OpenAI returned an invalid response structure.",
            )

    async def _call_gemini(
        self, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        api_key = self._settings.gemini_api_key or ""
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._settings.gemini_model}:generateContent"
        )
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.2,
            },
        }
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds * 2
            ) as client:
                resp = await client.post(
                    url,
                    headers={
                        "Content-Type": "application/json",
                        "x-goog-api-key": api_key,
                    },
                    json=payload,
                )
                resp.raise_for_status()
                response_data = resp.json()
            if not isinstance(response_data, dict):
                return LLMGenerationResult(
                    provider="gemini",
                    status="error",
                    warning="Gemini returned an invalid response structure.",
                )
            candidates = response_data.get("candidates")
            if not isinstance(candidates, list) or not candidates:
                reason = (
                    response_data.get("promptFeedback", {}).get("blockReason")
                    if isinstance(response_data.get("promptFeedback"), dict)
                    else None
                )
                suffix = f" ({reason})" if isinstance(reason, str) else ""
                return LLMGenerationResult(
                    provider="gemini",
                    status="error",
                    warning=f"Gemini returned no response candidate{suffix}.",
                )
            candidate = candidates[0]
            finish_reason = (
                candidate.get("finishReason")
                if isinstance(candidate, dict)
                else None
            )
            if finish_reason == "MAX_TOKENS":
                return LLMGenerationResult(
                    provider="gemini",
                    status="error",
                    warning="Gemini response exceeded the configured output token limit.",
                )
            content = candidate.get("content") if isinstance(candidate, dict) else None
            parts = content.get("parts") if isinstance(content, dict) else None
            raw = (
                "\n".join(
                    part["text"]
                    for part in parts
                    if isinstance(part, dict) and isinstance(part.get("text"), str)
                )
                if isinstance(parts, list)
                else None
            )
            return _parse_json_result("Gemini", raw)
        except httpx.HTTPError as exc:
            return _provider_request_failure("Gemini", exc)
        except (IndexError, KeyError, TypeError, ValueError):
            return LLMGenerationResult(
                provider="gemini",
                status="error",
                warning="Gemini returned an invalid response structure.",
            )

    async def _call_anthropic(
        self, system_prompt: str, user_prompt: str
    ) -> LLMGenerationResult:
        try:
            async with httpx.AsyncClient(
                timeout=self._settings.http_timeout_seconds * 2
            ) as client:
                resp = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": self._settings.anthropic_api_key or "",
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self._settings.anthropic_model,
                        "max_tokens": 2048,
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": user_prompt}],
                    },
                )
                resp.raise_for_status()
                response_data = resp.json()
            content_blocks = (
                response_data.get("content")
                if isinstance(response_data, dict)
                else None
            )
            raw = (
                "\n".join(
                    block["text"]
                    for block in content_blocks
                    if isinstance(block, dict) and isinstance(block.get("text"), str)
                )
                if isinstance(content_blocks, list)
                else None
            )
            return _parse_json_result("Anthropic", raw)
        except httpx.HTTPError as exc:
            return _provider_request_failure("Anthropic", exc)
        except (IndexError, KeyError, TypeError, ValueError):
            return LLMGenerationResult(
                provider="anthropic",
                status="error",
                warning="Anthropic returned an invalid response structure.",
            )
