"""FastAPI routes — the public interface of QABot Pro."""
import logging

from fastapi import APIRouter, HTTPException, Request

from app.agents.bug_analyzer import BugAnalyzerAgent
from app.agents.test_generator import TestGeneratorAgent
from app.core.config import settings
from app.core.models import (
    AnalyzeBugsRequest,
    AnalyzeBugsResponse,
    GenerateTestsRequest,
    GenerateTestsResponse,
    RunTestsRequest,
    RunTestsResponse,
    TestStatus,
)
from app.core.rate_limit import limiter
from app.tools.test_runner import TestRunner

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["qabot"])


@router.post("/tests/generate", response_model=GenerateTestsResponse)
@limiter.limit(settings.rate_limit_generate)
async def generate_tests(
    request: Request,  # required by slowapi to read client IP
    req: GenerateTestsRequest,
) -> GenerateTestsResponse:
    """Generate AI test cases for an API endpoint."""
    try:
        agent = TestGeneratorAgent()
        return await agent.generate(req)
    except Exception as e:
        logger.exception("Test generation failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tests/run", response_model=RunTestsResponse)
@limiter.limit(settings.rate_limit_run)
async def run_tests(
    request: Request,
    req: RunTestsRequest,
) -> RunTestsResponse:
    """Execute a batch of test cases against a target API."""
    runner = TestRunner(base_url=str(req.base_url), auth_token=req.auth_token)
    results = await runner.run_all(req.test_cases)

    passed = sum(1 for r in results if r.status == TestStatus.PASS)
    failed = sum(1 for r in results if r.status == TestStatus.FAIL)
    errors = sum(1 for r in results if r.status == TestStatus.ERROR)
    total = len(results)
    coverage = (passed / total * 100) if total else 0.0

    return RunTestsResponse(
        base_url=str(req.base_url),
        total=total,
        passed=passed,
        failed=failed,
        errors=errors,
        results=results,
        coverage_pct=round(coverage, 2),
    )


@router.post("/bugs/analyze", response_model=AnalyzeBugsResponse)
@limiter.limit(settings.rate_limit_analyze)
async def analyze_bugs(
    request: Request,
    req: AnalyzeBugsRequest,
) -> AnalyzeBugsResponse:
    """Analyze test results with AI and produce a bug report."""
    try:
        agent = BugAnalyzerAgent()
        return await agent.analyze(req)
    except Exception as e:
        logger.exception("Bug analysis failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health() -> dict[str, str]:
    """Simple liveness check — not rate-limited (used by Render's healthcheck)."""
    return {"status": "ok", "agent": "QABot Pro"}
