import json
import re
from pathlib import Path

import pytest
from faults import FAULTS, PRODUCT_FAULTS, TEST_FAULTS
from run_fault import failed_tests
from dataset import SPLIT_FILE

ROOT = Path(__file__).resolve().parent.parent


def test_store_and_catalog_list_the_same_faults():
    source = (ROOT / "demo-store/src/faults.ts").read_text()
    names_block = source.split("faultNames = [")[1].split("]")[0]
    assert re.findall(r"'(\w+)'", names_block) == [fault.name for fault in PRODUCT_FAULTS]


@pytest.mark.parametrize("fault", TEST_FAULTS, ids=lambda fault: fault.name)
def test_every_edit_still_matches_the_tests(fault):
    assert fault.edits
    for edit in fault.edits:
        assert edit.find in (ROOT / "tests" / edit.file).read_text()


def test_round_one_faults_are_all_development_now():
    round_one = json.loads((ROOT / "evals/results/round-1/split.json").read_text())
    assert json.loads(SPLIT_FILE.read_text())["development"] == sorted(round_one["development"] + round_one["final"])


def test_split_uses_every_fault_once_and_keeps_families_together():
    split = json.loads(SPLIT_FILE.read_text())
    assert sorted(split["development"] + split["final"]) == sorted(FAULTS)
    development_families = {FAULTS[name].family for name in split["development"]}
    final_families = {FAULTS[name].family for name in split["final"]}
    assert not development_families & final_families


def test_fault_names_do_not_appear_in_the_playwright_tests():
    text = "\n".join(path.read_text() for path in (ROOT / "tests").rglob("*.ts"))
    assert [name for name in FAULTS if name in text] == []


def test_failed_tests_reads_nested_suites_and_flaky_results():
    def spec(title, status):
        return {"title": title, "tests": [{"status": status}]}

    report = {"suites": [{
        "title": "ui/cart.spec.ts",
        "specs": [spec("passes", "expected")],
        "suites": [{"title": "Cart", "specs": [spec("breaks", "unexpected"), spec("wobbles", "flaky")]}],
    }]}
    assert failed_tests(report) == {
        "ui/cart.spec.ts > breaks": "failed",
        "ui/cart.spec.ts > wobbles": "flaky",
    }
