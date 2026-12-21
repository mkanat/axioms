"""Pin the space formalization's proof links to the ReasonSpace submodule."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "space/lean/ReasonSpace"
PAPER = ROOT / "space/formalized.md"
REPO = "https://github.com/mkanat/reasonspace"
BASE = rf"(?:lean/ReasonSpace|{re.escape(REPO)}/blob/[0-9a-f]{{40}})"
LINK = re.compile(rf"\[([^\]\n]+)\]\((?:lean|{BASE}/ReasonSpace/[^)\n]*)\)")
README = re.compile(rf"\]\({BASE}/README\.md\)")


def proof_commit() -> str:
    """Require the staged gitlink and the source tree used for line numbers to agree."""
    if not (PROJECT / ".git").exists():
        raise SystemExit("Run git submodule update --init space/lean/ReasonSpace")
    # A parent pre-commit hook can export a temporary index belonging to axioms.
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}
    }
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=PROJECT, env=env, text=True
    ).strip()
    staged = subprocess.check_output(
        ["git", "rev-parse", ":space/lean/ReasonSpace"], cwd=ROOT, text=True
    ).strip()
    if commit != staged:
        raise SystemExit("Stage the new ReasonSpace commit or run git submodule update")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=PROJECT, env=env):
        raise SystemExit("Commit ReasonSpace edits before refreshing paper links")
    return commit


def update(markdown: str) -> str:
    """Require exactly one paper link for each indexed caption."""
    base = f"{REPO}/blob/{proof_commit()}"
    entries: dict[str, str] = json.loads(
        subprocess.check_output(
            [sys.executable, "-S", "tools/proof_index.py", "--json"], cwd=PROJECT
        )
    )

    def replace(match: re.Match[str]) -> str:
        label = match[1]
        target = entries.pop(label, None)
        if target is None:
            raise SystemExit(f"Unregistered or repeated proof link: {label}")
        return f"[{label}]({base}/{target})"

    result = LINK.sub(replace, markdown)
    if entries:
        raise SystemExit("Missing proof links: " + ", ".join(entries))
    return README.sub(f"]({base}/README.md)", result)


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("Usage: python3 tools/space_proof_index.py [--check]")
    original = PAPER.read_text(encoding="utf-8")
    updated = update(original)
    if original != updated:
        if "--check" in sys.argv:
            raise SystemExit(
                "Run python3 tools/space_proof_index.py to refresh proof links"
            )
        PAPER.write_text(updated, encoding="utf-8")
        print(
            "Refreshed space/formalized.md. Rebuild with python3 tools/latex/build.py space/formalized.md"
        )
