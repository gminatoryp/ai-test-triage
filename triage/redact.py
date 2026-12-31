"""Step 2: remove secrets and personal data from the logs, then shorten them.

This runs before any rule, any output and any LLM. When in doubt it removes too much.
"""

import re
from dataclasses import replace

from .models import Failure

REMOVED = "[REMOVED]"
MAX_LOG_CHARS = 3_000
MAX_INPUT_CHARS = 50_000

CONTROL_CHARACTERS = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|[\x00-\x08\x0b-\x1f\x7f-\x9f]")

# Each pattern keeps group 1 (the label) and removes everything after it.
SECRET_PATTERNS = [
    # Header lines, such as "authorization: Bearer abc" or "set-cookie: session=abc"
    re.compile(r"(?im)(\b(?:proxy-authorization|authorization|set-cookie|cookie)[\"']?\s*[:=]\s*).+$"),
    re.compile(r"(?i)(\b(?:bearer|basic)\s+)[\w.~+/=-]{8,}"),
    # Named values, such as "apiKey": "abc" or ?token=abc
    re.compile(
        r"(?i)([\w-]{0,40}(?:token|secret|password|passwd|api[_-]?key|session(?:[_-]?id)?)[\"']?\s*[:=]\s*)"
        r"(?:\"[^\"\n]*\"|'[^'\n]*'|[^\s,;&}\"']+)"
    ),
    # Form values: typed by a test, shown in the page snapshot, or held in an input
    re.compile(r"(\b(?:fill|type|pressSequentially)\()(?:\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*'|`[^`]*`)"),
    re.compile(r"(?m)(- (?:textbox|searchbox|spinbutton|combobox)\b(?: \"(?:[^\"\\\n]|\\.)*\")?[^:\n]*: ).+$"),
    re.compile(r"(?i)(<input\b[^>\n]{0,500}?\bvalue=)\"[^\"\n]*\""),
    # Values that look like secrets or personal data wherever they appear
    re.compile(r"()-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.DOTALL),
    re.compile(r"()\beyJ[\w-]+\.[\w-]+\.[\w-]*"),
    re.compile(r"()\b(?:sk-|ghp_|gho_|ghs_|github_pat_|xox[abp]-|AKIA)[\w-]{10,}"),
    re.compile(r"()\b[0-9a-fA-F]{32,}\b"),
    re.compile(r"(\w://)[^/\s:@]{1,100}:[^/\s@]{1,100}(?=@)"),
    re.compile(r"()\b[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63})+"),
    re.compile(r"()\b(?:\d[ -]?){12,18}\d\b"),
]


def redact(text: str) -> str:
    text = CONTROL_CHARACTERS.sub("", text)
    for pattern in SECRET_PATTERNS:
        text = pattern.sub(rf"\1{REMOVED}", text)
    return text


def trim(text: str, limit: int = MAX_LOG_CHARS) -> str:
    """Keep the start and the end. The error is usually at one of them."""
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n[... {len(text) - 2 * half} characters left out ...]\n{text[-half:]}"


def clean(failure: Failure) -> Failure:
    """Return a copy that is safe to print, save or send."""
    return replace(
        failure,
        test=redact(failure.test),
        file=redact(failure.file),
        failed_at=redact(failure.failed_at),
        logs={name: trim(redact(text[:MAX_INPUT_CHARS])) for name, text in failure.logs.items()},
    )
