import asyncio
import unittest
from unittest.mock import patch

import httpx

from app.core.config import Settings
from app.integrations.llm_provider import DefaultLLMProvider


class FakeResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, object]:
        return {
            "choices": [
                {"message": {"content": '{"summary": "generated"}'}}
            ]
        }


class FakeAsyncClient:
    calls: list[dict[str, object]] = []

    def __init__(self, *args: object, **kwargs: object) -> None:
        pass

    async def __aenter__(self) -> "FakeAsyncClient":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def post(self, url: str, *, headers: dict[str, str], json: dict[str, object]):
        self.calls.append({"url": url, "headers": headers, "json": json})
        return FakeResponse()


class GeminiResponse:
    def __init__(self, payload: dict[str, object], status_code: int = 200) -> None:
        self.payload = payload
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            request = httpx.Request(
                "POST", "https://generativelanguage.googleapis.com/v1beta"
            )
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError(
                "request failed", request=request, response=response
            )

    def json(self) -> dict[str, object]:
        return self.payload


class GeminiAsyncClient:
    response: GeminiResponse
    error: Exception | None = None

    def __init__(self, *args: object, **kwargs: object) -> None:
        pass

    async def __aenter__(self) -> "GeminiAsyncClient":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def post(self, url: str, **kwargs: object) -> GeminiResponse:
        if type(self).error:
            raise type(self).error
        return type(self).response


class TestDefaultLLMProvider(unittest.TestCase):
    def setUp(self) -> None:
        FakeAsyncClient.calls.clear()
        GeminiAsyncClient.error = None

    def test_explicit_openrouter_provider_uses_configured_api(self) -> None:
        provider = DefaultLLMProvider(
            Settings(
                _env_file=None,
                default_ai_provider="openrouter",
                openrouter_api_key="test-openrouter-key",
                openrouter_model="test/model",
                gemini_api_key="test-gemini-key",
            )
        )

        with patch("app.integrations.llm_provider.httpx.AsyncClient", FakeAsyncClient):
            result = asyncio.run(
                provider.generate_json(system_prompt="system", user_prompt="user")
            )

        self.assertEqual(result.status, "live")
        self.assertEqual(result.provider, "openrouter")
        self.assertEqual(result.content, {"summary": "generated"})
        self.assertEqual(
            FakeAsyncClient.calls[0]["url"],
            "https://openrouter.ai/api/v1/chat/completions",
        )
        self.assertEqual(
            FakeAsyncClient.calls[0]["json"]["model"],
            "test/model",
        )

    def test_gemini_parses_fenced_json_response(self) -> None:
        GeminiAsyncClient.response = GeminiResponse(
            {
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {
                            "parts": [
                                {"text": '```json\n{"summary": "generated"}\n```'}
                            ]
                        },
                    }
                ]
            }
        )
        provider = DefaultLLMProvider(
            Settings(
                _env_file=None,
                default_ai_provider="gemini",
                gemini_api_key="test-gemini-key",
            )
        )

        with patch(
            "app.integrations.llm_provider.httpx.AsyncClient", GeminiAsyncClient
        ):
            result = asyncio.run(
                provider.generate_json(system_prompt="system", user_prompt="user")
            )

        self.assertEqual(result.status, "live")
        self.assertEqual(result.content, {"summary": "generated"})

    def test_gemini_empty_or_malformed_json_is_an_explicit_error(self) -> None:
        provider = DefaultLLMProvider(
            Settings(
                _env_file=None,
                default_ai_provider="gemini",
                gemini_api_key="test-gemini-key",
            )
        )
        responses = [
            {"candidates": [{"content": {"parts": [{"text": "  "}]}}]},
            {"candidates": [{"content": {"parts": [{"text": "not json"}]}}]},
        ]

        with patch(
            "app.integrations.llm_provider.httpx.AsyncClient", GeminiAsyncClient
        ):
            for response in responses:
                GeminiAsyncClient.response = GeminiResponse(response)
                result = asyncio.run(
                    provider.generate_json(system_prompt="system", user_prompt="user")
                )
                self.assertEqual(result.status, "error")
                self.assertIsNone(result.content)
                self.assertTrue(result.warning)

    def test_gemini_rate_limit_and_timeout_are_sanitized(self) -> None:
        api_key = "private-test-key"
        provider = DefaultLLMProvider(
            Settings(
                _env_file=None,
                default_ai_provider="gemini",
                gemini_api_key=api_key,
            )
        )

        with patch(
            "app.integrations.llm_provider.httpx.AsyncClient", GeminiAsyncClient
        ):
            GeminiAsyncClient.response = GeminiResponse({}, status_code=429)
            rate_limited = asyncio.run(
                provider.generate_json(system_prompt="system", user_prompt="user")
            )
            GeminiAsyncClient.error = httpx.ReadTimeout("timeout")
            timed_out = asyncio.run(
                provider.generate_json(system_prompt="system", user_prompt="user")
            )

        self.assertEqual(rate_limited.status, "error")
        self.assertIn("rate limit", rate_limited.warning.lower())
        self.assertNotIn(api_key, rate_limited.warning)
        self.assertEqual(timed_out.status, "error")
        self.assertIn("timed out", timed_out.warning)

    def test_missing_selected_provider_key_does_not_fall_back(self) -> None:
        provider = DefaultLLMProvider(
            Settings(
                _env_file=None,
                default_ai_provider="openrouter",
                gemini_api_key="test-gemini-key",
            )
        )

        result = asyncio.run(
            provider.generate_json(system_prompt="system", user_prompt="user")
        )

        self.assertEqual(result.provider, "openrouter")
        self.assertEqual(result.status, "unconfigured")
        self.assertFalse(FakeAsyncClient.calls)


if __name__ == "__main__":
    unittest.main()
