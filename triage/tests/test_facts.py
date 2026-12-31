import pytest
from helpers import attachment, attempt, write_report

from triage.collect import read_report
from triage.facts import TestRun, parse_requests, run_facts


def ran(*requests, passed=True, errors=()):
    return TestRun(passed, list(requests), list(errors))


def test_reads_paths_without_the_host_or_query():
    text = "GET http://localhost:4300/api/products?q=secret 200\nPOST /api/cart 201\nnot a request"
    assert parse_requests(text) == [("GET", "/api/products", 200), ("POST", "/api/cart", 201)]


def test_says_whether_a_failed_request_worked_elsewhere():
    this = ran(("GET", "/a", 401), ("GET", "/b", 400), passed=False)
    facts = run_facts(this, [this, ran(("GET", "/a", 200)), ran(("GET", "/a", 200), ("POST", "/b", 200))])
    assert facts.splitlines() == [
        "2 of 3 tests passed in this run.",
        "GET /a returned 401 in this test. The same address succeeded in 2 other tests.",
        "GET /b returned 400 in this test. The same address did not succeed in any other test.",
    ]


def test_a_404_lists_addresses_that_worked():
    this = ran(("GET", "/api/v2/items", 404), passed=False)
    facts = run_facts(this, [this, ran(("GET", "/api/items", 200), ("GET", "/style.css", 200))])
    assert facts.endswith("Addresses that worked in other tests: GET /api/items")


def test_a_value_that_changes_between_attempts_is_reported():
    errors = ['Received string:  "Order 7 confirmed"', 'Received string:  "Order 9 confirmed"']
    this = ran(passed=False, errors=errors)
    assert 'different on each attempt: "Order 7 confirmed", then "Order 9 confirmed"' in run_facts(this, [this])
    same = ran(passed=False, errors=errors[:1] * 2)
    assert "different" not in run_facts(same, [same])


def test_a_nearly_identical_address_is_pointed_out():
    this = ran(("GET", "/api/v2/items/7", 404), passed=False)
    assert "similar address GET /api/items/7 worked" in run_facts(this, [this, ran(("GET", "/api/items/7", 200))])
    assert "similar address" not in run_facts(this, [this, ran(("GET", "/api/orders", 200))])


@pytest.mark.parametrize(("expected", "received", "points_at_test"), [
    ("Order 1 confirmed", ["Order 7 confirmed", "Order 9 confirmed"], True),
    ("Order 1 confirmed", ["Order 7 confirmed", "Your cart is empty"], False),
    ("Order 1 confirmed", ["Something 7", "Something 9"], False),
    ("Total: $68", ["Order 5. Total: $34", "Order 8. Total: $34"], False),  # the total is wrong, not the test
    ("1", ["2", "3"], False),  # a bare count could be a real product bug
])
def test_a_fixed_number_that_keeps_changing(expected, received, points_at_test):
    errors = [f'Expected: "{expected}"\nReceived: "{value}"' for value in received]
    this = ran(passed=False, errors=errors)
    assert ("its number changes" in run_facts(this, [this])) == points_at_test


def test_facts_come_from_the_report(tmp_path):
    report = write_report(tmp_path, [attempt(attachments=[attachment("requests", "GET http://x/api/a 404")])])
    [failure] = read_report(report)
    assert "GET /api/a returned 404 in this test." in failure.logs["run"]
