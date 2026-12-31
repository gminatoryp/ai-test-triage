"""Facts about the whole run that one failure cannot show by itself.

A person would ask: did this request work in other tests? Did a retry get a different
value? Plain code answers these, so the model does not have to guess.
"""

import re
from collections import Counter
from dataclasses import dataclass
from urllib.parse import urlsplit

MAX_ADDRESSES = 8


@dataclass
class TestRun:
    """What one test did. Requests are (method, path, status), from the "requests" attachment."""

    __test__ = False  # tells pytest that this is not a test class

    passed: bool
    requests: list[tuple[str, str, int]]
    errors: list[str]  # one per attempt


def parse_requests(text: str) -> list[tuple[str, str, int]]:
    found = re.findall(r"^([A-Z]+) (\S+) (\d{3})$", text, re.MULTILINE)
    return [(method, urlsplit(url).path, int(status)) for method, url, status in found]


def run_facts(this: TestRun, everything: list[TestRun]) -> str:
    others = [test for test in everything if test is not this]
    lines = [f"{sum(test.passed for test in everything)} of {len(everything)} tests passed in this run."]

    failed = dict.fromkeys(request for request in this.requests if request[2] >= 400)
    for method, path, status in failed:
        successes = sum(any(r[:2] == (method, path) and r[2] < 400 for r in test.requests) for test in others)
        elsewhere = f"succeeded in {successes} other tests" if successes else "did not succeed in any other test"
        lines.append(f"{method} {path} returned {status} in this test. The same address {elsewhere}.")

    if any(status == 404 for _, _, status in failed):
        worked = Counter(
            f"{method} {path}"
            for test in others
            for method, path, status in set(test.requests)
            if status < 400 and "." not in path
        )
        for method, path, status in failed:
            similar = next((address for address in worked if differs_by_one_part(f"{method} {path}", address)), None)
            if status == 404 and similar:
                lines.append(f"{method} {path} was not found, but the similar address {similar} worked in other tests.")
        if worked:
            lines.append("Addresses that worked in other tests: " + ", ".join(a for a, _ in worked.most_common(MAX_ADDRESSES)))

    values = [received_value(error) for error in this.errors]
    if len(set(values)) > 1 and all(values):
        lines.append("The received value was different on each attempt: " + ", then ".join(values))
        expected = re.search(r"^Expected(?: string| substring| pattern)?:\s+[\"/](.+)[\"/]$", this.errors[0], re.MULTILINE)
        if expected and number_keeps_changing(expected[1], values):
            lines.append(f'The test expected the fixed text "{expected[1]}", but its number changes on every attempt.')
    return "\n".join(lines)


def differs_by_one_part(address: str, other: str) -> bool:
    """True for GET /api/v2/items and GET /api/items: the same address with one extra part."""
    longer, shorter = sorted([address.split("/"), other.split("/")], key=len, reverse=True)
    return any(longer[:i] + longer[i + 1:] == shorter for i in range(1, len(longer) - 1))


def number_keeps_changing(expected: str, values: list[str]) -> bool:
    """True if the test expected "Order 1" but got "Order 7", then "Order 9".

    The number the test asked for must be the one that changes. If the order number changes
    but a wrong total does not, the total may be a real product bug.
    """
    if not re.search(r"\d", expected) or not re.search(r"[A-Za-z]{3}", expected):
        return False  # a bare number, such as a cart count, could be a real product bug
    same_words = r"\d+".join(re.escape(part) for part in re.split(r"\d+", expected))
    found = [match[0] if (match := re.search(same_words, value)) else None for value in values]
    return None not in found and expected not in found and len(set(found)) == len(found)


def received_value(error: str) -> str:
    match = re.search(r"^Received(?: string)?:\s+(.{1,200})$", error, re.MULTILINE)
    return match[1].strip() if match else ""
