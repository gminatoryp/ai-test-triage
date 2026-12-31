"""Choose which faults are held back for the final test, once, before any rule is written.

    python evals/split.py    # writes evals/split.json, and refuses to overwrite it

Faults in the same family always stay together, so near-duplicates cannot be in both sets.
"""

import json
import random
from collections import Counter
from pathlib import Path

from faults import FAULTS

SPLIT_FILE = Path(__file__).with_name("split.json")
SEED = 2026
HELD_BACK = {"product_bug": 4, "test_bug": 3, "environment": 2}  # 9 of 27 faults


def choose_split(seed: int = SEED) -> dict[str, list[str]]:
    families = sorted({fault.family for fault in FAULTS.values()})
    picker = random.Random(seed)
    while True:
        # Take shuffled families until there are enough faults. Try again if the causes don't balance.
        picker.shuffle(families)
        final: list[str] = []
        for family in families:
            if len(final) >= sum(HELD_BACK.values()):
                break
            final += [fault.name for fault in FAULTS.values() if fault.family == family]
        if Counter(FAULTS[name].cause for name in final) == HELD_BACK:
            development = [name for name in FAULTS if name not in final]
            return {"development": sorted(development), "final": sorted(final)}


if __name__ == "__main__":
    if SPLIT_FILE.exists():
        raise SystemExit("evals/split.json already exists. The split is locked.")
    SPLIT_FILE.write_text(json.dumps(choose_split(), indent=2) + "\n")
    print(SPLIT_FILE.read_text())
