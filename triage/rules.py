"""Step 3: settle the obvious failures without an LLM.

Each rule looks for one clear sign. If no rule matches, the answer is "unsure".
Setup problems come first because they cause many other errors. A dropped connection,
for example, can stop a script from loading and make the page look broken.
"""

import re
from dataclasses import dataclass

from .models import ENVIRONMENT, PRODUCT_BUG, TEST_BUG, Failure, Result, unsure


@dataclass(frozen=True)
class Rule:
    name: str
    category: str
    logs: tuple[str, ...]  # which logs to search
    pattern: str
    reason: str
    next_step: str
    unless: str = ""  # the rule does not apply if this is also in that log


# A test that collects the page's errors and expects none prints one line for each error.
UNREACHABLE_FILE = (
    r'"Failed to load resource: net::ERR_(?:CERT_\w+|NAME_NOT_RESOLVED|INTERNET_DISCONNECTED'
    r'|PROXY_CONNECTION_FAILED|TUNNEL_CONNECTION_FAILED|CONNECTION_\w+)",?$'
)

RULES = [
    Rule(
        "browser_missing", ENVIRONMENT, ("error",),
        r"browserType\.launch: Executable doesn't exist",
        "The browser Playwright needs is not installed, so the test never started.",
        "Run `npx playwright install` on the machine that runs the tests.",
    ),
    Rule(
        "files_unreachable", ENVIRONMENT, ("error",),
        rf"^\+\s{{2,}}{UNREACHABLE_FILE}",
        "The test expects no page errors, and the only errors were files the browser could not download.",
        "Check this machine's internet access, proxy and certificates. If the address of a file is wrong, treat this as a product bug.",
        # Any other error in the list, or text left out of a long log, could be the real cause.
        unless=rf"^[-+]\s{{2,}}(?!\s|{UNREACHABLE_FILE})|^\[\.\.\. \d+ characters left out",
    ),
    Rule(
        "site_unreachable", ENVIRONMENT, ("error",),
        r"^(?!.*Failed to load resource).*(?:ERR_CONNECTION_REFUSED|ECONNREFUSED|ERR_NAME_NOT_RESOLVED|ENOTFOUND)",
        "The test could not connect to the site at all.",
        "Check that the site is running and that the test's base URL is correct.",
    ),
    Rule(
        "connection_dropped", ENVIRONMENT, ("error", "network"),
        r"^(?!.*Failed to load resource).*(?:socket hang up|ECONNRESET|ERR_CONNECTION_RESET|ERR_EMPTY_RESPONSE)",
        "A connection closed before the server answered.",
        "Check the network, proxy and server logs. If the server itself crashed, treat this as a product bug.",
    ),
    Rule(
        "bad_gateway", ENVIRONMENT, ("network", "api"),
        r"returned 502\b",
        "A gateway answered, but it could not reach the application behind it (502).",
        "Check that the application is running and that the gateway points at it.",
    ),
    Rule(
        "ambiguous_locator", TEST_BUG, ("error",),
        r"strict mode violation",
        "The test's locator matches more than one element, so Playwright does not know which one to use.",
        "Make the locator more specific, for example with a role and name or a test ID.",
    ),
    Rule(
        "wrong_address", TEST_BUG, ("run",),
        r"was not found, but the similar address .+ worked",
        "The test used an address that does not exist, while a nearly identical address worked in other tests.",
        "Correct the address in the test. If the address was meant to exist, treat this as a product bug.",
    ),
    Rule(
        "expects_fixed_number", TEST_BUG, ("run",),
        r"its number changes on every attempt",
        "The test expects one exact number, such as an order number, but the application gives a new one each time.",
        "Check the pattern of the text instead of one exact number.",
    ),
    Rule(
        "missing_sign_in", TEST_BUG, ("api",),
        r"^\s+\(.*no sign-in header was sent\)$",
        "The test called a protected address without sending a sign-in header.",
        "Add the sign-in header to this request in the test.",
    ),
    Rule(
        "server_error", PRODUCT_BUG, ("network", "api"),
        r"returned 500\b",
        "The server answered a request with an internal error (500).",
        "Find this request in the server logs and fix the error behind it.",
    ),
    Rule(
        "page_script_error", PRODUCT_BUG, ("console",),
        r"^Uncaught \w*Error",
        "The page's own JavaScript threw an error that nothing handled.",
        "Open the page with the browser console visible and trace the error to its script.",
    ),
]


def apply_rules(failure: Failure) -> Result:
    for rule in RULES:
        for log_name in rule.logs:
            log = failure.logs.get(log_name, "")
            quote = first_matching_line(rule.pattern, log)
            if quote and not (rule.unless and first_matching_line(rule.unless, log)):
                return Result(rule.category, [quote], rule.reason, rule.next_step, f"rule:{rule.name}")

    return unsure(failure, "no_rule_matched", "No rule recognised this failure.")


def first_matching_line(pattern: str, text: str) -> str:
    return next((line.strip() for line in text.splitlines() if re.search(pattern, line)), "")
