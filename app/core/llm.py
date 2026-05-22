"""Centralized Gemini LLM client via LangChain."""
import json
import logging
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """Thin wrapper around Gemini Flash for structured JSON output."""

    def __init__(self) -> None:
        if not settings.google_api_key:
            raise RuntimeError(
                "GOOGLE_API_KEY is not set. Get one free at "
                "https://aistudio.google.com/apikey and put it in .env"
            )

        self.llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key,
            temperature=settings.gemini_temperature,
            convert_system_message_to_human=True,
        )

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> dict[str, Any] | list[Any]:
        """Send a prompt, expect JSON back, parse it.

        Gemini doesn't have a strict JSON mode like OpenAI, so we
        instruct it firmly and clean the response defensively.
        """
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        try:
            response = await self.llm.ainvoke(messages)
            raw = response.content if isinstance(response.content, str) else str(response.content)
            return self._extract_json(raw)
        except Exception as e:
            logger.exception("LLM call failed")
            raise RuntimeError(f"LLM error: {e}") from e

    @staticmethod
    def _extract_json(text: str) -> Any:
        """Strip markdown fences and parse JSON.

        Gemini often wraps JSON in ```json ... ``` blocks even when
        told not to. We handle that here.
        """
        cleaned = text.strip()

        # Strip ```json ... ``` or ``` ... ``` fences
        fence_pattern = r"^```(?:json)?\s*(.*?)\s*```$"
        match = re.match(fence_pattern, cleaned, re.DOTALL)
        if match:
            cleaned = match.group(1)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            # Last-ditch: find the first { or [ and parse from there
            for start_char, end_char in [("[", "]"), ("{", "}")]:
                start = cleaned.find(start_char)
                end = cleaned.rfind(end_char)
                if start != -1 and end != -1 and end > start:
                    try:
                        return json.loads(cleaned[start : end + 1])
                    except json.JSONDecodeError:
                        continue
            raise ValueError(f"Could not parse JSON from LLM response: {e}") from e


# Singleton instance — lazily created so import doesn't fail without API key
_client: LLMClient | None = None


def get_llm() -> LLMClient:
    global _client
    if _client is None:
        _client = LLMClient()
    return _client
