"""Check matched local Masses without showing the new contexts."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.editions.write.repeat.cases import Prompt
from ai.training.editions.write.repeat.roles.verify import OUTPUT
from ai.training.editions.write.repeat.verify import issues

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
DATA = OUTPUT / "twins"
AUTHORS = ("march", "prism", "night", "town", "coast", "forest")


def pairs(author: str) -> Iterator[tuple[Prompt, Prompt]]:
    """Read the authored contrasting instructions in pairs."""
    source = HERE / "prompts" / f"{author}.tsv"
    rows = source.read_text(encoding="utf-8").splitlines()
    if len(rows) != 24:
        raise ValueError("Expected 24 lines")
    if any(len(row.split("\t")) != 5 for row in rows):
        raise ValueError("Expected 5 tab-separated fields per line")
    for i in range(0, len(rows), 2):
        yield Prompt.parse(rows[i]), Prompt.parse(rows[i + 1])


def verify(author: str) -> None:
    """Check positions, specified contrasts and distinct verbs."""
    errors = []
    seen = set()
    verbs = set()
    last = set()
    for n, (a, b) in enumerate(pairs(author), 1):
        neighbors = []
        for p, label in ((a, "subject"), (b, "object")):
            tag = f"{author}{n:02}{label[0]}"
            if p.key != tag or p.label != label:
                errors.append(f"Expected key {tag} with label {label}")
            problems = issues(p)
            errors.extend(f"{tag} {s}" for s in problems)
            if problems:
                continue
            if p.source in seen:
                errors.append(f"{tag} Duplicate source")
            seen.add(p.source)
            j = p.source.index("you", 1)
            neighbors.append((p.source[j - 1], p.source[j + 1]))
        if len(neighbors) != 2:
            continue
        prev, verb = neighbors[0]
        if neighbors[0] != neighbors[1]:
            errors.append(f"Pair {n} needs identical neighboring words")
        allowed = (
            {"before"}
            if n <= 4
            else {"after"}
            if n <= 8
            else {"watch", "help", "make", "notice"}
        )
        if prev not in allowed:
            errors.append(f"Pair {n} has the wrong preceding word")
        if verb in verbs:
            errors.append(f"Pair {n} repeats an earlier verb")
        verbs.add(verb)
        if n > 8:
            last.add(prev)
    if len(last) < 2:
        errors.append("Vary the preceding word in the last four pairs")
    if errors:
        raise SystemExit("\n".join(errors))
    print(author, 12, "contrasts verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("author", choices=AUTHORS)
    verify(parser.parse_args().author)
