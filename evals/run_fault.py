"""Run the Playwright tests with one fault switched on and save the real report.

    python evals/run_fault.py cart_total_ignores_quantity
    python evals/run_fault.py none          # healthy run
    python evals/run_fault.py --check-all   # run everything, write evals/fault-check.md
"""

import argparse
import base64
import json
import os
import secrets
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

from faults import FAULTS, PRODUCT_FAULTS, Fault
from gateway import start_gateway

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "evals" / ".work"
RESULTS = WORK / "results"
FIRST_PORT = 4310
PARALLEL_RUNS = 3


def copy_tests(fault: Fault | None, slot: int) -> Path:
    """Copy the tests for every run, so file paths never hint at a test fault."""
    copy = WORK / f"run{slot}"
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(ROOT / "tests", copy / "tests")
    shutil.copy(ROOT / "playwright.config.ts", copy)
    for edit in fault.edits if fault else []:
        path = copy / "tests" / edit.file
        text = path.read_text()
        if edit.find not in text:
            raise ValueError(f"{fault.name}: text to replace was not found in {edit.file}")
        path.write_text(text.replace(edit.find, edit.replace_with))
    return copy


def start_store(fault: Fault | None, port: int, admin_token: str) -> subprocess.Popen:
    store_fault = fault.name if fault in PRODUCT_FAULTS else ""
    env = os.environ | {"PORT": str(port), "STORE_FAULTS": store_fault, "STORE_ADMIN_TOKEN": admin_token}
    store = subprocess.Popen(["node", "demo-store/src/server.ts"], cwd=ROOT, env=env, stdout=subprocess.DEVNULL)
    for _ in range(50):
        if store.poll() is not None:
            raise RuntimeError("The store stopped during start-up. Is its port already in use?")
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/cart", timeout=1)
            return store
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.1)
    store.terminate()
    raise RuntimeError("The store did not start")


def run(name: str, slot: int = 0) -> dict:
    """Run the tests with one fault and return Playwright's JSON report.

    Runs in different slots use their own ports and folder, so they can overlap.
    """
    store_port = FIRST_PORT + slot * 2
    gateway_port = store_port + 1
    fault = None if name == "none" else FAULTS[name]
    copy = copy_tests(fault, slot)
    RESULTS.mkdir(parents=True, exist_ok=True)
    results_file = RESULTS / f"{name}.json"
    results_file.unlink(missing_ok=True)

    admin_token = secrets.token_hex(16)
    env = os.environ | {
        "BASE_URL": f"http://127.0.0.1:{gateway_port}",
        "RESULTS_FILE": str(results_file),
        "STORE_ADMIN_TOKEN": admin_token,
    }
    # A proxy on this computer would change what a network failure looks like.
    env = {key: value for key, value in env.items() if key.lower() not in ("http_proxy", "https_proxy", "all_proxy")}

    if name == "unknown_hostname":
        env["BASE_URL"] = f"http://demo-store.test:{gateway_port}"
    if name == "browser_not_installed":
        env["PLAYWRIGHT_BROWSERS_PATH"] = str(WORK / "browsers")
    if name == "admin_token_not_configured":
        del env["STORE_ADMIN_TOKEN"]

    store = gateway = None
    try:
        if name not in ("store_not_running", "gateway_cannot_reach_store"):
            store = start_store(fault, store_port, admin_token)
        if name != "store_not_running":
            gateway = start_gateway(
                gateway_port,
                store_port,
                delay_seconds=6 if name == "slow_network" else 0,
                drop_every=8 if name == "dropped_connections" else 0,
            )
        config, output = str(copy / "playwright.config.ts"), str(copy / "test-results")
        command = ["npx", "playwright", "test", "--config", config, "--output", output]
        subprocess.run(command, cwd=ROOT, env=env, stdout=subprocess.DEVNULL)
    finally:
        if gateway:
            gateway.shutdown()
            gateway.server_close()
        if store:
            store.terminate()
            store.wait()

    if not results_file.exists():
        raise RuntimeError(f"{name}: Playwright did not write a report")
    report = json.loads(results_file.read_text())
    keep_page_snapshots(report)
    results_file.write_text(json.dumps(report))
    return report


def all_tests(report: dict) -> Iterator[tuple[str, dict]]:
    """Yield ("file > title", test) for every test in a Playwright report."""

    def visit(suite: dict, file: str):
        for spec in suite.get("specs", []):
            for test in spec["tests"]:
                yield f"{file} > {spec['title']}", test
        for child in suite.get("suites", []):
            yield from visit(child, file)

    for suite in report["suites"]:
        yield from visit(suite, suite["title"])


def keep_page_snapshots(report: dict) -> None:
    """Store Playwright's page snapshots inside the report. The next run deletes the files."""
    for _, test in all_tests(report):
        for result in test["results"]:
            for attachment in result["attachments"]:
                if attachment["name"] == "error-context" and "path" in attachment:
                    content = Path(attachment.pop("path")).read_bytes()
                    attachment["body"] = base64.b64encode(content).decode()


def failed_tests(report: dict) -> dict[str, str]:
    """Return {test name: "failed" or "flaky"} for every test that failed at least once."""
    names = {"unexpected": "failed", "flaky": "flaky"}
    return {name: names[test["status"]] for name, test in all_tests(report) if test["status"] in names}


def check_all() -> bool:
    """Run every fault, a few at a time, and record how many tests each one breaks."""
    names = ["none", *FAULTS]
    free_slots: Queue[int] = Queue()
    for slot in range(PARALLEL_RUNS):
        free_slots.put(slot)

    def run_in_free_slot(name: str) -> dict[str, str]:
        slot = free_slots.get()
        try:
            return failed_tests(run(name, slot))
        finally:
            free_slots.put(slot)

    rows, ok = [], True
    with ThreadPoolExecutor(PARALLEL_RUNS) as pool:
        for name, failures in zip(names, pool.map(run_in_free_slot, names)):
            flaky = sum(status == "flaky" for status in failures.values())
            good = not failures if name == "none" else bool(failures)
            ok = ok and good
            cause = "healthy" if name == "none" else FAULTS[name].cause
            rows.append(f"| {name} | {cause} | {len(failures) - flaky} | {flaky} | {'yes' if good else 'NO'} |")
            print(rows[-1], flush=True)
    header = [
        "# Fault check",
        "",
        "Written by `python evals/run_fault.py --check-all`. Counts come from real runs.",
        "",
        "| Fault | True cause | Failed tests | Flaky tests | As expected |",
        "|---|---|---|---|---|",
    ]
    (ROOT / "evals" / "fault-check.md").write_text("\n".join(header + rows) + "\n")
    return ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the tests with one fault switched on")
    parser.add_argument("fault", nargs="?", choices=["none", *FAULTS])
    parser.add_argument("--check-all", action="store_true")
    args = parser.parse_args()
    if args.check_all:
        raise SystemExit(0 if check_all() else 1)
    if not args.fault:
        parser.error("give a fault name or --check-all")
    for test_name, status in failed_tests(run(args.fault)).items():
        print(f"{status:7} {test_name}")
