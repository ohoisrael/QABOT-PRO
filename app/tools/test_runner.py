"""Executes HTTP test cases against a target API."""
import logging
import time
from typing import Optional

import httpx

from app.core.models import TestCase, TestResult, TestStatus

logger = logging.getLogger(__name__)


class TestRunner:
    """Runs HTTP-based test cases. No AI here — pure execution."""

    def __init__(self, base_url: str, auth_token: Optional[str] = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        # Generous timeout — APIs can be slow, but don't hang forever
        self.timeout = httpx.Timeout(15.0, connect=5.0)

    async def run_one(self, test: TestCase) -> TestResult:
        """Execute a single test case and grade it."""
        url = f"{self.base_url}{test.path}"
        headers = dict(test.headers)
        if self.auth_token and "Authorization" not in headers:
            headers["Authorization"] = f"Bearer {self.auth_token}"

        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.request(
                    method=test.method.value,
                    url=url,
                    headers=headers,
                    json=test.body,
                )
            elapsed_ms = int((time.perf_counter() - start) * 1000)

            return self._grade(test, response, elapsed_ms)

        except httpx.TimeoutException:
            return TestResult(
                test_case_id=test.id,
                title=test.title,
                status=TestStatus.ERROR,
                expected_status=test.expected_status,
                error_message="Request timed out after 15s",
            )
        except httpx.RequestError as e:
            return TestResult(
                test_case_id=test.id,
                title=test.title,
                status=TestStatus.ERROR,
                expected_status=test.expected_status,
                error_message=f"Request failed: {e}",
            )

    @staticmethod
    def _grade(
        test: TestCase,
        response: httpx.Response,
        elapsed_ms: int,
    ) -> TestResult:
        """Compare actual response against expected. Pass or fail."""
        # Status code is the primary check
        status_ok = response.status_code == test.expected_status

        # Body content check — only if specified
        body_ok = True
        body_text = response.text[:500]  # Snippet only
        if test.expected_body_contains:
            for needle in test.expected_body_contains:
                if needle not in response.text:
                    body_ok = False
                    break

        passed = status_ok and body_ok
        return TestResult(
            test_case_id=test.id,
            title=test.title,
            status=TestStatus.PASS if passed else TestStatus.FAIL,
            actual_status=response.status_code,
            expected_status=test.expected_status,
            response_time_ms=elapsed_ms,
            response_snippet=body_text,
            error_message=(
                None
                if passed
                else f"Expected {test.expected_status}, got {response.status_code}"
            ),
        )

    async def run_all(self, tests: list[TestCase]) -> list[TestResult]:
        """Run a batch of tests sequentially (avoid overwhelming target)."""
        results = []
        for test in tests:
            logger.info("Running test %s: %s", test.id, test.title)
            result = await self.run_one(test)
            results.append(result)
        return results
