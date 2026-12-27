#!/usr/bin/env python3
"""Build the "Do you still need this bridge?" table in README.md from capabilities.json.

  python3 native/capabilities.py            write the table
  python3 native/capabilities.py --check    exit 1 if the README does not match the data (CI runs this)
"""
import datetime
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = HERE.parent / "README.md"
START, END = "<!-- native:start -->", "<!-- native:end -->"
# Each state has a shape and a word, so the table never depends on color.
STATES = {
    "KEEP": "◆ Use the bridge",
    "NATIVE": "✔ Built in now. Deprecated here for this use",
    "REPLACED": "↻ Deprecated: use a newer tool",
    "ENDING": "✖ Deprecated: will be removed",
}
FIELDS = ("id", "job", "bridge", "state", "since", "native", "proof")


def render(data: dict) -> str:
    datetime.date.fromisoformat(data["checked"])
    ids = [f["id"] for f in data["features"]]
    if len(ids) != len(set(ids)):
        raise ValueError("two features have the same id")
    rows = []
    for f in data["features"]:
        if any(not f.get(k) or "|" in f[k] or "\n" in f[k] for k in FIELDS):
            raise ValueError(f"{f.get('id')}: a field is missing, or holds a | or a new line")
        datetime.date.fromisoformat(f["since"])
        rows.append(f"| {f['job']} | {STATES[f['state']]} | {f['bridge']} | {f['native']} | {f['proof']} |")
    return "\n".join([
        START,
        f"Last checked: {data['checked']}.",
        "",
        "| What you want | Status | In this bridge | In Duet itself | How we know |",
        "|---|---|---|---|---|",
        *rows,
        END,
    ])


def updated(readme: str, block: str) -> str:
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(END) < readme.index(START):
        raise ValueError("README.md needs one start mark, then one end mark")
    return readme[:readme.index(START)] + block + readme[readme.index(END) + len(END):]


def main() -> int:
    old = README.read_text(encoding="utf-8")
    new = updated(old, render(json.loads((HERE / "capabilities.json").read_text(encoding="utf-8"))))
    if "--check" in sys.argv[1:]:
        if new != old:
            print("README.md does not match native/capabilities.json. Run: python3 native/capabilities.py")
        return int(new != old)
    README.write_text(new, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
