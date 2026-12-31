"""Compare locked first answers with only the two game-year columns."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.paragraph_facts.career.discover import OUTPUT
from ai.training.paragraph_facts.career.predict import Choice
from ai.training.paragraph_facts.transfer.discover import PANEL, subjects

if TYPE_CHECKING:
    from ai.training.paragraph_facts.career.discover import Pair

ANSWERS = "6b8791244ae8686677247dac4e3519a920f992711d18ae4bf0e1e74dc7a10680"


def verify() -> None:
    """Require the recorded file digests before reading the reference."""
    files = set()
    for manifest in ("before.sha256", "outputs.sha256"):
        for line in (
            Path(__file__).with_name(manifest).read_text(encoding="utf-8").splitlines()
        ):
            want, name = line.split()
            path = Path(name)
            if hashlib.sha256(path.read_bytes()).hexdigest() != want:
                raise ValueError(f"Changed file {name}")
            files.add(path)
    if OUTPUT not in files:
        raise ValueError("Predictions missing from manifest")


class Item(NamedTuple):
    """One name and its two requests, including absent pages."""

    key: str
    page: str
    choice: Choice
    table: dict[str, Pair]
    cues: list[int]
    coverage: list[list[str]]
    target: Pair

    def hit(self, method: str = "both") -> bool:
        """Require both exact spellings in the requested order."""
        return self.table[method] == self.target

    def possible(self, part: int) -> bool:
        """Check for both Masses, allowing a single occurrence of a shared label."""
        return all(v in self.coverage[part] for v in self.target)


def load() -> list[Item]:
    """Verify complete, ordered predictions before opening columns six and seven."""
    verify()
    keys = list(subjects())
    rows = [json.loads(s) for s in OUTPUT.read_text(encoding="utf-8").splitlines()]
    if len(keys) != 9174 or [row[0] for row in rows] != keys:
        raise ValueError("Incomplete predictions")
    data = (PANEL / "answers.tsv").read_bytes()
    if hashlib.sha256(data).hexdigest() != ANSWERS:
        raise ValueError("Changed reference")
    items = []
    for line, record in zip(data.decode().splitlines(), rows, strict=True):
        key, page, _, trace, table, cues, coverage = record
        ref = line.split("\t")
        if ref[0] != key or len(ref) != 7:
            raise ValueError("Reference order changed")
        answers = {k: (x, y) for k, (x, y) in table.items()}
        target = ref[5], ref[6]
        choice = Choice(
            answers["basic"],
            answers["both"],
            trace[2],
            trace[3],
            (trace[4][0], trace[4][1]),
        )
        items.append(Item(key, page, choice, answers, cues, coverage, target))
    return items


def report(group: str, items: list[Item]) -> None:
    """Keep missing subjects in each denominator and count gains and losses."""
    print(group, len(items), "headings", sum(bool(it.page) for it in items))
    print("both present", [sum(it.possible(i) for it in items) for i in range(3)])
    print("method debut final blank_debut blank_final both gain loss")
    for method in items[0].table:
        hits = [sum(w.table[method][i] == w.target[i] for w in items) for i in (0, 1)]
        empty = [sum(not w.table[method][i] for w in items) for i in (0, 1)]
        paired = sum(w.hit(method) for w in items)
        gain = sum(w.hit() and not w.hit(method) for w in items)
        loss = sum(w.hit(method) and not w.hit() for w in items)
        print(method, *hits, *empty, paired, gain, loss)
    for part, unit in enumerate(("opening", "article")):
        absent = [w for w in items if w.page and not w.cues[part]]
        print(
            "neither cue in", unit, len(absent), "correct", sum(w.hit() for w in absent)
        )


def score() -> None:
    """Report the two strata separately and inspect examples in fixed key order."""
    items = load()
    different = [w for w in items if w.target[0] != w.target[1]]
    same = [w for w in items if w.target[0] == w.target[1]]
    report("all", items)
    report("distinct", different)
    report("same", same)
    names = subjects()
    groups = {
        "without cues": [w for w in different if w.hit() and not w.cues[1]],
        "same": [w for w in same if w.hit()],
        "interval gain": [w for w in different if w.hit() and not w.hit("basic")],
        "interval loss": [w for w in different if not w.hit() and w.hit("basic")],
        "miss": [
            w for w in different if w.possible(1) and not w.hit() and w.choice.origin
        ],
    }
    for kind, group in groups.items():
        if group:
            w = group[0]
            print(kind, names[w.key], w.page, w.target, w.choice)


if __name__ == "__main__":
    score()
