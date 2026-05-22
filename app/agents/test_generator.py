"""AI agent that generates test cases from an API endpoint description."""
import json
import logging
from typing import Any

from app.core.llm import get_llm
from app.core.models import (
    GenerateTestsRequest,
    GenerateTestsResponse,
    HttpMethod,
    TestCase,
)

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are QABot Pro, an expert QA engineer that generates \
comprehensive test cases for REST APIs.

Your job: given an endpoint description, produce a JSON array of test cases \
covering happy path, edge cases, validation, and security.

RULES:
1. Output ONLY valid JSON. No markdown, no commentary, no explanation outside the JSON.
2. Generate 6-10 test cases.
3. Cover these categories: happy_path, edge_case, validation, security.
4. Use realistic test data. Don't use placeholders like "string" or "value".
5. For security tests, include XSS, SQL injection, and auth bypass attempts.
6. Each test case must have a unique ID like "TC-001", "TC-002".

OUTPUT FORMAT (exact JSON array):
[
  {
    "id": "TC-001",
    "title": "Short descriptive title",
    "description": "What this test verifies",
    "method": "POST",
    "path": "/api/users",
    "headers": {"Content-Type": "application/json"},
    "body": {"name": "Jane Doe", "email": "jane@example.com"},
    "expected_status": 201,
    "expected_body_contains": ["id"],
    "category": "happy_path"
  }
]
"""


class TestGeneratorAgent:
    """Generates test cases for an API endpoint using Gemini."""

    async def generate(
        self, request: GenerateTestsRequest
    ) -> GenerateTestsResponse:
        user_prompt = self._build_prompt(request)
        logger.info("Generating tests for %s %s", request.method, request.endpoint)

        raw_tests = await get_llm().generate_json(SYSTEM_PROMPT, user_prompt)

        if not isinstance(raw_tests, list):
            raise ValueError(
                f"Expected JSON array of test cases, got {type(raw_tests).__name__}"
            )

        test_cases = [self._coerce_test_case(tc) for tc in raw_tests]
        logger.info("Generated %d test cases", len(test_cases))

        return GenerateTestsResponse(
            endpoint=request.endpoint,
            test_cases=test_cases,
            total=len(test_cases),
        )

    @staticmethod
    def _build_prompt(req: GenerateTestsRequest) -> str:
        schema_text = (
            f"\nSchema:\n{json.dumps(req.schema_, indent=2)}"
            if req.schema_
            else ""
        )
        return (
            f"Endpoint: {req.method.value} {req.endpoint}\n"
            f"Description: {req.description}\n"
            f"Auth required: {req.auth_required}"
            f"{schema_text}\n\n"
            "Generate the JSON array of test cases now."
        )

    @staticmethod
    def _coerce_test_case(raw: dict[str, Any]) -> TestCase:
        """Defensively convert LLM dict into a TestCase, filling missing fields."""
        return TestCase(
            id=str(raw.get("id", "TC-???")),
            title=str(raw.get("title", "Untitled test")),
            description=str(raw.get("description", "")),
            method=HttpMethod(str(raw.get("method", "GET")).upper()),
            path=str(raw.get("path", "/")),
            headers=raw.get("headers") or {},
            body=raw.get("body"),
            expected_status=int(raw.get("expected_status", 200)),
            expected_body_contains=raw.get("expected_body_contains"),
            category=str(raw.get("category", "happy_path")),
        )
