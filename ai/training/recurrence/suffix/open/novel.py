"""Check exact six-position replies against whole training articles paragraph by paragraph."""

from __future__ import annotations

import argparse
import subprocess
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.recurrence.ledger import DATA, numbers
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.open.score import candidates
from ai.training.recurrence.suffix.open.write import OUTPUT
from ai.training.recurrence.suffix.write import INDEX
from ai.training.recurrence.survey import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.recurrence.ledger import Seq

type Places = dict[Seq, tuple[int, int]]


def find(exe: Path, v: Vocab, queries: set[Seq], root: Path, first: int) -> Places:
    """Choose one anchor in each query. Report the earliest full match within a paragraph."""
    spans = sorted(queries)
    if any(not z or len(z) > 6 or min(z) < 1 for z in spans):
        raise ValueError("Expected one to six ordinary Masses")
    needed = {v.words[x]: x for z in spans for x in z}
    local: dict[int, int] = {}
    with (root / "words").open(encoding="utf-8") as source:
        for i, line in enumerate(source):
            w = needed.get(line.rstrip("\n"))
            if w:
                local[w] = i
    counts = memoryview((root / "counts").read_bytes()).cast("I")
    starts = memoryview((root / "starts").read_bytes()).cast("I")
    lines = []
    for i, z in enumerate(spans):
        if all(x in local for x in z):
            ids = [local[x] for x in z]
            j = min(range(len(z)), key=lambda k: counts[ids[k] + 1] - counts[ids[k]])
            lines.append(" ".join(map(str, (i, len(z), j, *ids))))
    run = subprocess.run(
        [exe, root / "text", str(len(counts) - 1)],
        check=True,
        input="\n".join(lines),
        text=True,
        capture_output=True,
    )
    out = {}
    for line in run.stdout.splitlines():
        i, p = numbers(line)
        z = spans[i]
        r = bisect_right(starts, p) - 1
        if z in out or r < 0 or p + len(z) >= starts[r + 1]:
            raise ValueError("Duplicate or out-of-bounds match")
        out[z] = (first + r, p - starts[r])
    print(root, len(lines), len(out), flush=True)
    return out


class Choice(NamedTuple):
    """A proposed return before comparison against either training source."""

    row: int
    x: Seq
    reply: Seq
    truth: Seq
    visible: bool
    complete: bool
    samples: tuple[str, ...]


def choices(split: str, v: Vocab) -> Iterator[Choice]:
    """Collect the exact first cut for each predicted return in each panel."""
    seen = set()
    for t in candidates(split, v):
        if not t.own:
            continue
        m = t.own.marker
        z = m.proposal
        q = len(t.visible)
        repeat = 0 not in z and any(t.visible[i : i + 6] == z for i in range(q - 5))
        groups = ["all"]
        if not t.old:
            groups.append("outside")
        if not t.old or not t.old.previous:
            groups.append("additional")
        for name in list(groups):
            if t.clear:
                groups.append(name + "_clear")
            key = (name, t.row, q + m.step, m.width)
            if key not in seen:
                groups.append(name + "_first")
                seen.add(key)
        yield Choice(
            t.row,
            t.visible[: m.width],
            z,
            t.truth,
            repeat,
            m.width + m.step <= 6,
            tuple(groups),
        )


@dataclass
class Result:
    """Only count absence of a complete sequence of six ordinary tokens."""

    targets: int = 0
    novel_targets: int = 0
    proposals: int = 0
    novel_proposals: int = 0
    matches: int = 0
    novel: int = 0
    visible: int = 0
    whole_x: int = 0
    known_x: int = 0
    known_masses: int = 0
    pages: set[int] = field(default_factory=set)
    answers: set[Seq] = field(default_factory=set)

    def add(self, v: Vocab, c: Choice, observed: Places) -> None:
        """Keep proposal and reference denominators separate."""
        p = c.reply
        if 0 not in c.truth:
            self.targets += 1
            self.novel_targets += c.truth not in observed
        if 0 in p:
            return
        self.proposals += 1
        self.novel_proposals += p not in observed
        if p != c.truth:
            return
        self.matches += 1
        if p in observed:
            return
        self.novel += 1
        self.visible += c.visible
        self.whole_x += c.complete
        self.known_x += c.complete and c.x in observed
        self.known_masses += max(p) < v.first_new
        self.pages.add(c.row)
        self.answers.add(p)

    def report(self, sample: str) -> None:
        """Retain repeated answers in the numerator, exposing unique counts too."""
        print(
            sample,
            self.targets,
            self.novel_targets,
            self.proposals,
            self.novel_proposals,
            self.matches,
            self.novel,
            len(self.pages),
            len(self.answers),
            self.visible,
            self.whole_x,
            self.known_x,
            self.known_masses,
        )


def verify(split: str, queries: set[Seq], leads: Places, full: Places) -> None:
    """Compare all queries shared with the parent's independent indexed search."""
    common = 0
    with (DATA / f"{split}.seen").open(encoding="utf-8") as f:
        for s in f:
            row = numbers(s)
            x = row[4:]
            if x not in queries:
                continue
            common += 1
            if (row[0] >= 0) != (x in leads) or (row[2] >= 0) != (x in full):
                raise ValueError("Different exposure in indexed search")
    print("Cross-checked", common, "common queries")


def run(split: str) -> None:
    """Find opening spellings, targets and proposals across both training sources."""
    exe = compile_program("suffix/open/look")
    v = Vocab(INDEX)
    cases = list(choices(split, v))
    queries = {seq for c in cases for seq in (c.reply, c.x, c.truth) if 0 not in seq}
    leads = find(exe, v, queries, INDEX, 0)
    full: Places = {}
    for part in shards():
        full.update(find(exe, v, queries - full.keys(), part.directory, part.first))
    if leads.keys() - full.keys():
        raise ValueError("Missing lead among full training paragraphs")
    verify(split, queries, leads, full)
    with (OUTPUT / f"{split}.seen").open("w", encoding="ascii") as f:
        for z in sorted(queries):
            print(*leads.get(z, (-1, -1)), *full.get(z, (-1, -1)), *z, file=f)
    print(
        "panel targets novel proposals novel exact novel pages sequences visible completeX seenX all_lead_Masses"
    )
    for name, places in (("lead", leads), ("full", full)):
        panels: dict[str, Result] = defaultdict(Result)
        for c in cases:
            for sample in c.samples:
                panels[sample].add(v, c, places)
        for sample, result in panels.items():
            result.report(name + "_" + sample)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
