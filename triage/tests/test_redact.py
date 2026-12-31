import time

import pytest

from triage.models import Failure
from triage.redact import MAX_LOG_CHARS, clean, redact, trim

# (text, the part that must disappear). Every value is made up.
SECRETS = [
    ("  - authorization: Bearer abc123def456", "abc123def456"),
    ('headers: {"Authorization": "Basic dXNlcjpwYXNz"}', "dXNlcjpwYXNz"),
    ("  - cookie: session=s3ss10n; theme=dark", "s3ss10n"),
    ("  - set-cookie: session=s3ss10n; Path=/; HttpOnly", "s3ss10n"),
    ("curl -H 'x: Bearer abc123def456'", "abc123def456"),
    ("GET /reset?token=abc123 returned 500", "abc123"),
    ('{"apiKey": "abc 123", "ok": true}', "abc 123"),
    ("password = 'hunter2'", "hunter2"),
    ("ACCESS_TOKEN=abc123", "abc123"),
    ("- fill(\"Test Shopper\")", "Test Shopper"),
    ("await page.getByLabel('Name').fill('Test Shopper');", "Test Shopper"),
    ('fill("say \\"hi\\" Shopper")', "Shopper"),
    ('- textbox "Name" [ref=e12]: Test Shopper', "Test Shopper"),
    ('- textbox "Name: first" [active]: Test Shopper', "Test Shopper"),
    ('<input id="zip" value="12345">', "12345"),
    ("eyJhbGciOi.eyJzdWIi.c2lnbmF0", "eyJzdWIi"),
    ("key sk-made-up-key-000000", "sk-made-up-key-000000"),
    ("id 0123456789abcdef0123456789abcdef", "0123456789abcdef"),
    ("https://user:hunter2@example.com/", "hunter2"),
    ("order for shopper@example.com", "shopper@example.com"),
    ("card 4111 1111 1111 1111", "4111 1111"),
    ("-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----", "abc"),
]


@pytest.mark.parametrize(("text", "secret"), SECRETS)
def test_secrets_are_removed(text, secret):
    cleaned = redact(text)
    assert secret not in cleaned
    assert "[REMOVED]" in cleaned


@pytest.mark.parametrize("text", [
    'Expected: "$25.00"',
    "POST http://127.0.0.1:4311/api/checkout returned 500",
    '{"error":"A valid admin token is required"}',
    "waiting for getByRole('button', { name: 'Add to cart' })",
    "at /home/dev/tests/ui/cart.spec.ts:12:5",
    '- button "Search"',
])
def test_useful_evidence_is_kept(text):
    assert redact(text) == text


def test_terminal_codes_are_removed():
    assert redact("\x1b[31mred\x1b[39m\x07 text") == "red text"


def test_long_logs_keep_both_ends():
    text = trim("START" + "x" * 10_000 + "END")
    assert text.startswith("START") and text.endswith("END")
    assert len(text) < MAX_LOG_CHARS + 100


def test_clean_covers_every_log_and_leaves_the_original_alone():
    secret = "token=abc123"
    names = ["error", "console", "network", "api", "page", "diff"]
    original = Failure(f"test {secret}", "a.ts", 1, "a.ts:1", ["failed"], dict.fromkeys(names, secret))
    assert "abc123" not in repr(clean(original))
    assert original.logs["error"] == secret


@pytest.mark.parametrize("text", ["a" * 200_000, "token" * 40_000, '"' * 200_000, "<input " * 30_000, "1 " * 100_000])
def test_hostile_input_does_not_hang(text):
    started = time.monotonic()
    clean(Failure("t", "a.ts", 1, "", ["failed"], {"error": text}))
    assert time.monotonic() - started < 2
