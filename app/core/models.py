"""Pydantic models defining all request/response shapes."""
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field, HttpUrl


# ============================================================
# Enums
# ============================================================

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TestStatus(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    ERROR = "error"
    SKIPPED = "skipped"


class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


# ============================================================
# Test generation
# ============================================================

class GenerateTestsRequest(BaseModel):
    """Ask QABot to generate test cases for a given endpoint."""
    endpoint: str = Field(..., description="API path, e.g. /api/users")
    method: HttpMethod = Field(default=HttpMethod.POST)
    description: str = Field(..., description="What the endpoint does")
    schema_: Optional[dict[str, Any]] = Field(
        default=None,
        alias="schema",
        description="Optional request schema",
    )
    auth_required: bool = Field(default=True)


class TestCase(BaseModel):
    """A single AI-generated test case."""
    id: str
    title: str
    description: str
    method: HttpMethod
    path: str
    headers: dict[str, str] = Field(default_factory=dict)
    body: Optional[dict[str, Any]] = None
    expected_status: int
    expected_body_contains: Optional[list[str]] = None
    category: str = Field(..., description="happy_path | edge_case | security | validation")


class GenerateTestsResponse(BaseModel):
    endpoint: str
    test_cases: list[TestCase]
    total: int


# ============================================================
# Test execution
# ============================================================

class RunTestsRequest(BaseModel):
    """Run a batch of test cases against a base URL."""
    base_url: HttpUrl
    test_cases: list[TestCase]
    auth_token: Optional[str] = Field(
        default=None,
        description="Bearer token if endpoints require auth",
    )


class TestResult(BaseModel):
    test_case_id: str
    title: str
    status: TestStatus
    actual_status: Optional[int] = None
    expected_status: int
    response_time_ms: Optional[int] = None
    error_message: Optional[str] = None
    response_snippet: Optional[str] = None


class RunTestsResponse(BaseModel):
    base_url: str
    total: int
    passed: int
    failed: int
    errors: int
    results: list[TestResult]
    coverage_pct: float


# ============================================================
# Bug analysis
# ============================================================

class AnalyzeBugsRequest(BaseModel):
    """Have the AI analyze test results and produce a bug report."""
    results: list[TestResult]
    context: Optional[str] = Field(
        default=None,
        description="Extra info, e.g. tech stack or recent changes",
    )


class Bug(BaseModel):
    id: str
    title: str
    severity: Severity
    affected_endpoint: str
    root_cause: str
    suggested_fix: str
    related_test_ids: list[str] = Field(default_factory=list)


class AnalyzeBugsResponse(BaseModel):
    summary: str
    bugs: list[Bug]
    total: int
    by_severity: dict[str, int]
