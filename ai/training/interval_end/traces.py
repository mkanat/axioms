"""Check whole continuations and audit which changed completions are new."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK
from ai.training.interval_end.ledger import cases
from ai.training.interval_end.observations import Pairs
from ai.training.interval_end.overlap import screened
from ai.training.interval_end.population import document
from ai.training.interval_end.write import STEPS, retain

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.interval_end.ledger import Case

HORIZONS = (1, 2, 3, 6)


def encode(words: list[int]) -> str:
    """Write a nonempty list of spelling IDs as a single field."""
    return ",".join(map(str, words))


def decode(field: str) -> list[int]:
    """Read the integer IDs without any lexical lookups."""
    return list(map(int, field.split(",")))


class Run(NamedTuple):
    """Use a real End only at an actual paragraph boundary."""

    local: list[int]
    once: list[int]
    firm: list[int]
    truth: list[int]

    def hit(self, k: int) -> tuple[bool, bool, bool]:
        """Count matching End as completion at all subsequent horizons."""
        ref = self.truth[:k]
        return self.local[:k] == ref, self.once[:k] == ref, self.firm[:k] == ref


def read(stream: TextIO, i: int, case: Case, line: list[int]) -> Run:
    """Verify the visible coordinates and all first written tokens against the ledger."""
    row, p, index, flags, a, b, c = next(stream).split()
    if (int(row), int(p), int(index), int(flags)) != (case.row, case.p, i, case.flags):
        raise ValueError("Continuation and ledger desynchronized")
    reference = line[case.p : case.p + STEPS]
    if len(reference) < STEPS:
        reference.append(0)
    r = Run(decode(a), decode(b), decode(c), reference)
    if (
        r.local[0] != case.direct[1]
        or r.once[0] != r.firm[0]
        or r.firm[0] != case.word("firm")
    ):
        raise ValueError("Inconsistent start of continuation")
    for tokens in r:
        if 0 in tokens[:-1] or (len(tokens) != STEPS and tokens[-1] != 0):
            raise ValueError("Invalid endpoint of continuation")
    return r


def repeated(words: list[int]) -> bool:
    """Flag an immediate triple repetition or an immediately repeated pair."""
    return any(
        words[j - 2] == words[j - 1] == words[j] for j in range(2, len(words))
    ) or any(words[j - 3 : j - 1] == words[j - 1 : j + 1] for j in range(3, len(words)))


@dataclass(slots=True)
class Tally:
    """Measure the same exactness comparisons with and without early endings."""

    n: int = 0
    changes: int = 0
    recursive: int = 0
    totals: Counter[str] = field(default_factory=Counter)
    loops: list[int] = field(default_factory=lambda: [0, 0])

    def add(self, r: Run) -> None:
        """Keep repeated alignment distinct from a single first step."""
        self.n += 1
        self.changes += r.local[0] != r.firm[0]
        self.recursive += r.once != r.firm
        self.loops[0] += repeated(r.local)
        self.loops[1] += repeated(r.firm)
        for k in HORIZONS:
            plain, once, firm = r.hit(k)
            self.totals[f"local{k}"] += plain
            self.totals[f"once{k}"] += once
            self.totals[f"firm{k}"] += firm
            self.totals[f"gain{k}"] += firm and not once
            self.totals[f"loss{k}"] += once and not firm


def tags(i: int, c: Case, r: Run, pairs: Pairs) -> list[str]:
    """Name each planned set of requests without inspecting later hits."""
    out = []
    if i % 16 == 0:
        out.append("sample")
    if c.flags & 64:
        out.append("available")
    if r.local[0] != r.firm[0]:
        out.append("changed")
        if not pairs.contains(c.given[-1], r.firm[0]):
            out.append("novel")
        if c.actions["firm"].d > 2:
            out.append("far")
    return out


HEADER = "book row p u gap z local answer d new seen_prefix seen_all second open letters exposure local_run once_run firm_run reference"


def details(tab: Index, src: str, c: Case, r: Run, *, novel: bool) -> list[str | int]:
    """Test whether the entire origin, gap or proposed output has a training witness."""
    action = c.actions["firm"]
    u = action.origin(c.given)
    gap = c.given[1 - action.d :]
    prior = u + gap
    seen = tab.contains(prior)
    complete = seen and tab.contains([*prior, action.z])
    if complete and novel:
        raise ValueError("Inconsistent adjacent-word index")
    return [
        src,
        c.row,
        c.p,
        encode(u),
        encode(gap),
        action.z,
        c.direct[1],
        c.answer,
        action.d,
        int(novel),
        int(seen),
        int(complete),
        c.direct[2],
        c.word("firm_open"),
        c.word("firm_letters"),
        c.word("firm_exposure"),
        *(encode(w) for w in r),
    ]


def joined(tab: Index, directory: Path, src: str) -> Iterator[tuple[int, Case, Run]]:
    """Require exactly one continuation for every retained prompt."""
    doc = document(tab, src)
    with (directory / (src + ".runs")).open(encoding="utf-8") as f:
        for i, c in enumerate(cases(doc, directory / (src + ".bin"))):
            if retain(i, c.given[-1], c.flags):
                yield i, c, read(f, i, c, doc.rows[c.row])
        if f.read():
            raise ValueError("Unused continuations")


def inspect(panel: str) -> None:
    """Retain audit rows for every first-token change, including losses and ties."""
    directory = WORK / panel
    tab = Index(HERE)
    pairs = Pairs()
    measured: dict[str, Tally] = defaultdict(Tally)
    with (directory / "changes.tsv").open("w", encoding="utf-8") as out:
        print(*HEADER.split(), sep="\t", file=out)
        for src in screened(panel):
            for i, c, r in joined(tab, directory, src):
                groups = tags(i, c, r, pairs)
                for tag in groups:
                    measured[tag].add(r)
                    if 0 not in r.truth:
                        measured[tag + "/full"].add(r)
                if "changed" in groups:
                    print(
                        *details(tab, src, c, r, novel="novel" in groups),
                        sep="\t",
                        file=out,
                    )
    with (directory / "runs.tsv").open("w", encoding="utf-8") as out:
        print(
            "subset",
            "n",
            "changed",
            "later",
            "local_loop",
            "firm_loop",
            *measured["sample"].totals,
            sep="\t",
            file=out,
        )
        for key, t in sorted(measured.items()):
            print(
                key,
                t.n,
                t.changes,
                t.recursive,
                *t.loops,
                *t.totals.values(),
                sep="\t",
                file=out,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "primary", "repeat"))
    inspect(parser.parse_args().panel)
