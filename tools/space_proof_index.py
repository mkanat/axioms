"""Refresh Lean links in space/formalized.md and the ReasonSpace README by declaration name.

Scan the project's top-level declarations without loading Lean or mathlib.
Audit.lean independently verifies the indexed names and their dependencies.
The paper links to proof-index.tsv captions as [caption](lean). The README uses
reference links whose definitions are named by declaration, as
[Lean.Name]: ReasonSpace/File.lean#L1.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SPACE = Path(__file__).resolve().parents[1] / "space"
PROJECT = SPACE / "lean" / "ReasonSpace"
INDEX = PROJECT / "proof-index.tsv"
PAPER = SPACE / "formalized.md"
README = PROJECT / "README.md"
LINK = re.compile(r"\[([^\]\n]+)\]\(lean(?:/ReasonSpace/ReasonSpace/[^)\n]*)?\)")
COMMAND = re.compile(
    r"^(?:@\[[^\]]*\]\s+)?(?:noncomputable )?"
    r"(namespace|end|theorem|lemma|structure|inductive|abbrev|def) ([\w.']+)"
)
COMMENT = re.compile(r"/-|-/")
README_REFERENCE = re.compile(
    r"^\[([\w.']+)\]: ReasonSpace/\S*\.lean#L\d+$", re.MULTILINE
)
README_INLINE = re.compile(r"\]\([^)\s]*\.lean#L\d+\)")


def locations(source: Path, names: set[str]) -> dict[str, str]:
    """Resolve indexed names using the namespace scopes of the proof files."""
    found: dict[str, str] = {}
    for path in source.rglob("*.lean"):
        scopes: list[str] = []
        depth = 0
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if depth or "/-" in line:
                for delimiter in COMMENT.findall(line.partition("--")[0]):
                    depth += 1 if delimiter == "/-" else -1
                continue
            if line.startswith((" ", "--")) or not (cmd := COMMAND.match(line)):
                continue
            kind, local = cmd.groups()
            if kind == "namespace":
                scopes.append(local)
            elif kind == "end":
                if scopes and scopes[-1] == local:
                    scopes.pop()
            else:
                name = ".".join([*scopes, local])
                if name in names:
                    if name in found:
                        raise SystemExit(f"Ambiguous Lean declaration {name}")
                    found[name] = f"{path.relative_to(SPACE).as_posix()}#L{number}"
    if missing := names - found.keys():
        raise SystemExit("Missing Lean declarations: " + ", ".join(sorted(missing)))
    return found


def update_readme(markdown: str) -> str:
    """Point each README reference definition at its declaration's current line."""
    if README_INLINE.search(markdown):
        raise SystemExit(
            "Use a reference link named by declaration for line anchors in the ReasonSpace README"
        )
    names = set(README_REFERENCE.findall(markdown))
    targets = locations(PROJECT / "ReasonSpace", names)

    def replace(match: re.Match[str]) -> str:
        target = targets[match[1]].removeprefix("lean/ReasonSpace/")
        return f"[{match[1]}]: {target}"

    return README_REFERENCE.sub(replace, markdown)


def update(markdown: str) -> str:
    """Require a unique declaration for every caption before changing the paper."""
    entries: dict[str, str] = {}
    for row in INDEX.read_text(encoding="utf-8").splitlines():
        label, _, name = row.partition("\t")
        if not label or not name or "\t" in name or label in entries:
            raise SystemExit(f"Invalid or duplicate proof index entry: {row}")
        entries[label] = name
    targets = locations(PROJECT / "ReasonSpace", set(entries.values()))

    def replace(match: re.Match[str]) -> str:
        label = match[1]
        name = entries.pop(label, None)
        if name is None:
            raise SystemExit(f"Unregistered or repeated proof link: {label}")
        return f"[{label}]({targets[name]})"

    result = LINK.sub(replace, markdown)
    if entries:
        raise SystemExit("Missing proof links: " + ", ".join(entries))
    return result


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("Usage: python3 tools/space_proof_index.py [--check]")
    for path, refresh, rebuild in (
        (
            PAPER,
            update,
            " Rebuild with python3 tools/latex/build.py space/formalized.md",
        ),
        (README, update_readme, ""),
    ):
        original = path.read_text(encoding="utf-8")
        updated = refresh(original)
        if original != updated:
            if "--check" in sys.argv:
                raise SystemExit(
                    "Run python3 tools/space_proof_index.py to refresh proof links"
                )
            path.write_text(updated, encoding="utf-8")
            print(f"Refreshed {path.relative_to(SPACE.parent).as_posix()}.{rebuild}")
