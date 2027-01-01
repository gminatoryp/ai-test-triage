"""The two records passed between the steps: a failure going in, a result coming out."""

from dataclasses import dataclass, field

PRODUCT_BUG = "product_bug"
TEST_BUG = "test_bug"
ENVIRONMENT = "environment"
UNSURE = "unsure"
CATEGORIES = [PRODUCT_BUG, TEST_BUG, ENVIRONMENT, UNSURE]


@dataclass
class Failure:
    test: str  # full test name
    file: str  # test file, relative to the test folder
    line: int
    failed_at: str  # where the error was thrown, as "file:line"
    attempts: list[str]  # status of each attempt, such as ["failed", "passed"]
    # Log text by source: error, console, network, api, page, run, diff
    logs: dict[str, str] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)  # logs the report names but we could not open

    @property
    def flaky(self) -> bool:
        """An attempt failed and a later retry passed. The LLM is never asked about this."""
        return len(self.attempts) > 1 and self.attempts[-1] == "passed"

    @property
    def retries_run(self) -> int:
        return max(len(self.attempts) - 1, 0)


@dataclass
class Result:
    category: str
    evidence: list[str]  # exact quotes from the cleaned logs
    reason: str
    next_step: str
    decided_by: str  # "rule:<name>", "llm" or "fallback:<why>"


def unsure(failure: Failure, why: str, reason: str) -> Result:
    """The safe answer whenever there is no better one."""
    return Result(
        category=UNSURE,
        evidence=failure.logs.get("error", "").strip().splitlines()[:1],
        reason=reason,
        next_step="Read the evidence and decide whether the test's expectation is still correct.",
        decided_by=f"fallback:{why}",
    )
