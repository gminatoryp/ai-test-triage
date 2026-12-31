import pytest

from triage.models import Failure
from triage.rules import apply_rules


def failure(**logs):
    return Failure("a test", "a.spec.ts", 1, "a.spec.ts:2", ["failed"], logs)


@pytest.mark.parametrize(("logs", "category", "rule"), [
    ({"error": "Error: browserType.launch: Executable doesn't exist at /x"}, "environment", "browser_missing"),
    ({"error": "Error: page.goto: net::ERR_CONNECTION_REFUSED at http://x/"}, "environment", "site_unreachable"),
    ({"error": "getaddrinfo ENOTFOUND demo"}, "environment", "site_unreachable"),
    ({"error": "apiRequestContext.fetch: socket hang up"}, "environment", "connection_dropped"),
    ({"error": "Error: strict mode violation: resolved to 2 elements"}, "test_bug", "ambiguous_locator"),
    ({"error": "x", "network": "POST /api returned 500"}, "product_bug", "server_error"),
    ({"error": "x", "console": "Uncaught TypeError: null"}, "product_bug", "page_script_error"),
])
def test_clear_signs_are_settled(logs, category, rule):
    result = apply_rules(failure(**logs))
    assert (result.category, result.decided_by) == (category, f"rule:{rule}")
    assert all(any(quote in text for text in logs.values()) for quote in result.evidence)


def test_a_dropped_connection_wins_over_the_script_error_it_causes():
    result = apply_rules(failure(
        error="element(s) not found",
        network="GET /common.js failed: net::ERR_EMPTY_RESPONSE",
        console="Uncaught ReferenceError: callApi is not defined",
    ))
    assert result.category == "environment"


@pytest.mark.parametrize("logs", [
    {"error": 'Expected: "$25.00"\nReceived: "$12.50"'},
    {"error": "TimeoutError: locator.click: Timeout 4000ms exceeded."},
    {"error": "x", "api": "GET /api/items/5000 returned 200"},
    {"error": ""},
    {},
])
def test_unclear_failures_stay_unsure(logs):
    assert apply_rules(failure(**logs)).category == "unsure"
