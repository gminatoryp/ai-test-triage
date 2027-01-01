"""Bugs written into the store's code, to measure `triage-fix`.

The store's own faults are switches, so their names stand in the code. Here the switches are
taken out first. The model then sees an ordinary store with one ordinary bug.
"""

import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = "demo-store"
PLAIN_PAGES = """import { readFileSync } from 'node:fs';

const publicFolder = new URL('../public/', import.meta.url);

export function readPublicFile(file: string): string {
  return readFileSync(new URL(file, publicFolder), 'utf8');
}
"""


@dataclass(frozen=True)
class Bug:
    number: int
    final: bool  # held back: not run until the fixer is finished
    file: str
    right: str
    wrong: str


# The split was fixed before any model was run on these.
BUGS = [
    Bug(1, False, "src/cart.ts", "product.priceCents * quantity", "product.priceCents + quantity"),
    Bug(2, False, "src/cart.ts", "cart.set(productId, (cart.get(productId) ?? 0) + quantity)", "cart.set(productId, quantity)"),
    Bug(3, False, "src/server.ts", "p.name.toLowerCase().includes(query)", "p.name.includes(query)"),
    Bug(4, False, "src/server.ts", r"/^\d{5}$/", r"/^\d{4}$/"),
    Bug(5, False, "public/common.js", "toFixed(2)", "toFixed(1)"),
    Bug(6, False, "public/product.js", "money(data.priceCents)", "money(data.price)"),
    Bug(7, False, "public/index.js", "items.length === 0", "items.length === 1"),
    Bug(8, False, "public/checkout.html", 'for="zip"', 'for="zip-code"'),
    Bug(9, True, "src/server.ts", "orders.push(order);\n  clearCart(res.locals.sessionId);", "orders.push(order);"),
    Bug(10, True, "src/server.ts", "quantity < 1 ||", "quantity < 0 ||"),
    Bug(11, True, "public/common.js", "textContent = data.itemCount", "textContent = data.items"),
    Bug(12, True, "public/cart.js", "items/${item.productId}`", "items/${item.id}`"),
]


def without_switches(name: str, code: str) -> str:
    """The healthy store, with no sign that switches ever existed."""
    if name == "pages.ts":
        return PLAIN_PAGES
    code = re.sub(r"import \{ isOn \} from '\./faults\.ts';\n", "", code)
    code = re.sub(r"isOn\('\w+'\) \? .+? : ", "", code)  # a ? b : c
    code = re.sub(r" (?:\|\||&&) !?isOn\('\w+'\)", "", code)
    code = re.sub(r"  if \(isOn\('\w+'\)[^\n]*\{\n.*?\n  \}\n", "", code, flags=re.DOTALL)
    code = re.sub(r"  if \(isOn\('\w+'\)\) return[^\n]*\n", "", code)
    code = code.replace("    const counted = quantity;\n", "").replace("* counted", "* quantity")
    code = code.replace("  const extra = 0;\n", "").replace("{ ...product, priceCents: product.priceCents + extra }", "product")
    return code.replace("let addRequests = 0;\n", "").replace("  addRequests += 1;\n\n", "")


def build_project(folder: Path, bug: Bug | None) -> None:
    """Make a small git project that holds the store, its tests and at most one bug."""
    for name in (STORE, "tests"):
        shutil.copytree(ROOT / name, folder / name)
    for name in ("package.json", "playwright.config.ts", "tsconfig.json"):
        shutil.copy(ROOT / name, folder)
    (folder / STORE / "src" / "faults.ts").unlink()
    for path in (folder / STORE / "src").iterdir():
        path.write_text(without_switches(path.name, path.read_text()))
    if bug:
        path = folder / STORE / bug.file
        code = path.read_text()
        if code.count(bug.right) != 1:
            raise ValueError(f"Bug {bug.number}: its text must appear exactly once")
        path.write_text(code.replace(bug.right, bug.wrong))
    for command in (
        ["init", "-q"], ["config", "user.name", "Evaluation"], ["config", "user.email", "evaluation@example.com"],
        ["config", "commit.gpgsign", "false"], ["add", "."], ["commit", "-q", "-m", "Store"],
    ):
        subprocess.run(["git", *command], cwd=folder, check=True, capture_output=True)
    (folder / "node_modules").symlink_to(ROOT / "node_modules")


def answer_key(bug: Bug):
    """A stand-in for the model that always knows the answer. It proves the rest of the tool works."""
    def ask(instructions: str, data: str, schema: dict) -> str:
        name = f"{STORE}/{bug.file}"
        answer = {"explanation": "From the answer key.", "file": name}
        if "old" in schema["properties"]:
            return json.dumps({**answer, "old": bug.wrong, "new": bug.right})
        code = re.sub(r"(?m)^\d+: ", "", data.split(f"## File: {name}\n")[1].split("\n\n## File: ")[0])
        start = code.index(bug.wrong)
        first, last = code[:start].count("\n"), code[: start + len(bug.wrong)].count("\n")
        new = "\n".join(code.split("\n")[first : last + 1]).replace(bug.wrong, bug.right)
        return json.dumps({**answer, "first_line": first + 1, "last_line": last + 1, "new": new})
    return ask
