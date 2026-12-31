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
        if worked:
            lines.append("Addresses that worked in other tests: " + ", ".join(a for a, _ in worked.most_common(MAX_ADDRESSES)))

    values = [received_value(error) for error in this.errors]
    if len(set(values)) > 1 and all(values):
        lines.append("The received value was different on each attempt: " + ", then ".join(values))
    return "\n".join(lines)


def received_value(error: str) -> str:
    match = re.search(r"^Received(?: string)?:\s+(.{1,200})$", error, re.MULTILINE)
    return match[1].strip() if match else ""
