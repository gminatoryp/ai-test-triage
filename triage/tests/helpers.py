"""Builds small Playwright-shaped reports for the unit tests. These are not evaluation data."""

import base64
import json


def attachment(name, text):
    return {"name": name, "contentType": "text/plain", "body": base64.b64encode(text.encode()).decode()}


def attempt(status="failed", error="Error: it broke", attachments=()):
    result = {"status": status, "errors": [], "attachments": list(attachments)}
    if status != "passed":
        result["errors"] = [{"message": error}]
        result["errorLocation"] = {"file": "/work/tests/ui/cart.spec.ts", "line": 12, "column": 5}
    return result


def write_report(folder, attempts, status="unexpected", title="adds an item", errors=()):
    spec = {
        "title": title,
        "file": "ui/cart.spec.ts",
        "line": 10,
        "tests": [{"status": status, "results": attempts}],
    }
    report = {
        "config": {"rootDir": "/work/tests"},
        "suites": [{"title": "ui/cart.spec.ts", "specs": [], "suites": [{"title": "Cart", "specs": [spec]}]}],
        "errors": list(errors),
    }
    path = folder / "results.json"
    path.write_text(json.dumps(report))
    return path
