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
    ({"error": "x", "api": "GET /api returned 502: Bad Gateway"}, "environment", "bad_gateway"),
    ({"error": "x", "api": "GET /api returned 401: {}\n  (no sign-in header was sent)"}, "test_bug", "missing_sign_in"),
    ({"error": "x", "run": "GET /v2/a was not found, but the similar address GET /a worked in other tests."}, "test_bug", "wrong_address"),
    ({"error": "x", "run": 'The test expected the fixed text "Order 1", but its number changes on every attempt.'}, "test_bug", "expects_fixed_number"),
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
    {"error": "x", "api": "GET /api returned 401: {}\n  (a sign-in header was sent)"},
    {"error": "x", "network": "GET /api returned 401\n  (no sign-in header was sent)"},  # sent by the page, not the test
    {"error": ""},
    {},
])
def test_unclear_failures_stay_unsure(logs):
    assert apply_rules(failure(**logs)).category == "unsure"


def page_errors(*received, expected="- Array []"):
    """What Playwright prints when a test collects the page's errors and expects none."""
    items = "\n".join(f'+   "{item}",' for item in received)
    return (
        "Error: expect(received).toEqual(expected) // deep equality\n\n"
        f"- Expected  - 1\n+ Received  + 5\n\n{expected}\n+ Array [\n{items}\n+ ]"
    )


BLOCKED = "Failed to load resource: net::ERR_CERT_AUTHORITY_INVALID"


@pytest.mark.parametrize("code", ["CERT_AUTHORITY_INVALID", "NAME_NOT_RESOLVED", "INTERNET_DISCONNECTED", "TUNNEL_CONNECTION_FAILED"])
def test_only_unreachable_files_is_an_environment_problem(code):
    line = f"Failed to load resource: net::ERR_{code}"
    result = apply_rules(failure(error=page_errors(line, line)))
    assert (result.category, result.decided_by) == ("environment", "rule:files_unreachable")
    assert line in result.evidence[0]


@pytest.mark.parametrize("error", [
    page_errors(BLOCKED, "TypeError: cart is undefined"),
    page_errors("Failed to load resource: net::ERR_NAME_NOT_RESOLVED", "TypeError: cart is undefined"),
    page_errors("Failed to load resource: net::ERR_CONNECTION_RESET", "TypeError: cart is undefined"),
    page_errors(BLOCKED, "Failed to load resource: the server responded with a status of 404 (Not Found)"),
    page_errors("Failed to load resource: net::ERR_BLOCKED_BY_CSP"),  # the site's own security setting
    page_errors(BLOCKED, expected='- Array [\n-   "Card declined",\n- ]'),  # an expected message is missing
    page_errors(BLOCKED) + "\n[... 900 characters left out ...]\n",  # another error may be hidden
])
def test_unreachable_files_do_not_hide_another_problem(error):
    assert apply_rules(failure(error=error)).category == "unsure"


def test_an_unreachable_file_in_the_console_does_not_explain_a_wrong_price():
    assert apply_rules(failure(error='Expected: "$25.00"\nReceived: "$12.50"', console=BLOCKED)).category == "unsure"
