"""AI agent that analyzes test failures and produces a bug report."""
import json
import logging
from collections import Counter
from typing import Any

from app.core.llm import get_llm
from app.core.models import (
    AnalyzeBugsRequest,
    AnalyzeBugsResponse,
    Bug,
    Severity,
    TestStatus,
)

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are QABot Pro's bug analysis engine. Given a list of \
failed test results, you produce structured bug reports.

RULES:
1. Output ONLY valid JSON. No markdown, no commentary.
2. Group related failures into single bugs when they share a root cause.
3. Provide a concrete suggested fix — not vague advice.
4. Severity scale:
   - critical: data loss, security breach, total outage
   - high: feature broken, auth issues, data corruption risk
   - medium: edge cases, validation gaps, UX issues
   - low: cosmetic, minor inconsistencies
5. Be specific — reference the actual endpoint and test IDs.

OUTPUT FORMAT (exact JSON object):
{
  "summary": "One paragraph executive summary of findings",
  "bugs": [
    {
      "id": "BUG-001",
      "title": "Short bug title",
      "severity": "critical",
      "affected_endpoint": "/api/orders",
      "root_cause": "What's actually broken and why",
      "suggested_fix": "Concrete code-level fix recommendation",
      "related_test_ids": ["TC-003", "TC-007"]
    }
  ]
}
"""


class BugAnalyzerAgent:
    """Analyzes test failures using Gemini to produce a bug report."""

    async def analyze(
        self, request: AnalyzeBugsRequest
    ) -> AnalyzeBugsResponse:
        failed = [
            r for r in request.results
            if r.status in (TestStatus.FAIL, TestStatus.ERROR)
        ]

        if not failed:
            return AnalyzeBugsResponse(
                summary="All tests passed. No bugs detected.",
                bugs=[],
                total=0,
                by_severity={},
            )

        user_prompt = self._build_prompt(request, failed)
        logger.info("Analyzing %d failed tests", len(failed))

        raw = await get_llm().generate_json(SYSTEM_PROMPT, user_prompt)
        if not isinstance(raw, dict):
            raise ValueError(
                f"Expected JSON object from analyzer, got {type(raw).__name__}"
            )

        bugs = [self._coerce_bug(b) for b in raw.get("bugs", [])]
        by_severity = dict(Counter(b.severity.value for b in bugs))

        return AnalyzeBugsResponse(
            summary=str(raw.get("summary", "Analysis complete.")),
            bugs=bugs,
            total=len(bugs),
            by_severity=by_severity,
        )

    @staticmethod
    def _build_prompt(req: AnalyzeBugsRequest, failed: list) -> str:
        # Serialize the failures compactly — full body would be too much
        failure_text = json.dumps(
            [
                {
                    "test_id": r.test_case_id,
                    "title": r.title,
                    "expected_status": r.expected_status,
                    "actual_status": r.actual_status,
                    "error": r.error_message,
                    "response_snippet": (r.response_snippet or "")[:200],
                }
                for r in failed
            ],
            indent=2,
        )
        context = f"\nContext: {req.context}" if req.context else ""
        return (
            f"Failed test results:\n{failure_text}"
            f"{context}\n\n"
            "Analyze these failures and produce the bug report JSON now."
        )

    @staticmethod
    def _coerce_bug(raw: dict[str, Any]) -> Bug:
        # Normalize severity — LLM sometimes returns "Critical" or "CRITICAL"
        sev_raw = str(raw.get("severity", "medium")).lower().strip()
        try:
            severity = Severity(sev_raw)
        except ValueError:
            severity = Severity.MEDIUM

        return Bug(
            id=str(raw.get("id", "BUG-???")),
            title=str(raw.get("title", "Untitled bug")),
            severity=severity,
            affected_endpoint=str(raw.get("affected_endpoint", "unknown")),
            root_cause=str(raw.get("root_cause", "")),
            suggested_fix=str(raw.get("suggested_fix", "")),
            related_test_ids=raw.get("related_test_ids") or [],
        )
