import re

from triage.cli import triage
from triage.models import Failure
from triage.report import COMMENT_MARKER, comment


def triaged(count=1, test="cart > adds", error="Error: broke", **logs):
    failure = Failure(test, "a.ts", 1, "a.ts:2", ["failed", "passed"], {"error": error, **logs})
    return [(failure, triage(failure))] * count


def test_shows_the_cause_and_evidence():
    text = comment(triaged(network="POST /api returned 500"))
    assert text.startswith(COMMENT_MARKER)
    assert "**1 failed or flaky:** 1 product bug" in text
    assert "### PRODUCT BUG, flaky: passed on a retry" in text
    assert "POST /api returned 500" in text


def test_an_unsure_failure_shows_its_error_openly():
    text = comment(triaged(error="Error: not equal\nExpected: 1\nReceived: 2"))
    assert "Received: 2" in text
    assert "<details>" not in text


def test_no_failures():
    assert "No failed tests" in comment([])


def test_log_text_cannot_escape_its_code_block():
    attack = "```\n</details>\n@everyone [click](http://evil.example)\n<img src=x>"
    text = comment(triaged(test="`@everyone` <b>x</b>\n# title", error=attack))
    outside = re.sub(r"(?ms)^(`{3,})text\n.*?^\1$", "", text)
    outside = re.sub(r"`[^`\n]*`", "", outside)
    assert not re.search(r"@everyone|evil|<img|<b>|^# title", outside, re.MULTILINE)


def test_stays_under_the_github_limit():
    error = "\n".join(["é" * 5000] * 50)
    for logs in ({}, {"network": "POST /" + "a" * 5000 + " returned 500"}):
        text = comment(triaged(count=200, test="t" * 5000, error=error, **logs))
        assert len(text) < 65_000
    assert "180 more are in" in text
