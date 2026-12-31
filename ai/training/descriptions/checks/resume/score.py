"""Recompute exact whole-answer success after moving the opening forward."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.inventory import records, suffixes
from ai.training.descriptions.checks.ledger import read, read_pages, rule
from ai.training.descriptions.checks.panels import roster
from ai.training.descriptions.checks.requests import DATA, file_digest, location, verify
from ai.training.descriptions.checks.resume.path import (
    WIDTHS,
    changes,
    direct,
    first,
    resume,
)
from ai.training.descriptions.checks.resume.routes import bound
from ai.training.descriptions.checks.score import publish

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.inventory import Found
    from ai.training.descriptions.checks.panels import Roster
    from ai.training.descriptions.checks.resume.path import Stop
    from ai.training.descriptions.checks.score import Row


@dataclass(slots=True)
class Summary:
    """Count gains and losses within the same article before changing subjects."""

    n: int = 0
    pages: int = 0
    direct: int = 0
    exact: int = 0
    gains: int = 0
    losses: int = 0
    up: int = 0
    down: int = 0
    longer: int = 0
    shorter: int = 0
    direct_words: int = 0
    correct_words: int = 0
    wrong: int = 0
    early: int = 0
    overlong: int = 0
    passes: int = 0
    limit: int = 0
    repeated: int = 0
    calls: int = 0
    _net: int = 0
    _last: int = -1
    _changed: int = 0
    _first: int = 0

    def _end(self) -> None:
        self.up += self._net > 0
        self.down += self._net < 0
        self._net = 0

    def add(self, i: int, k: int, before: Stop, after: Stop) -> None:
        """Compare the two proposed paths at the same start."""
        if i != self._last:
            if i < self._last:
                raise ValueError("Out-of-order article")
            self._end()
            self.pages += 1
            self._last = i
        a, b = before.exact(), after.exact()
        self.n += 1
        self.direct += a
        self.exact += b
        self.gains += b and not a
        self.losses += a and not b
        self._net += b - a
        self.longer += after.through > before.through
        self.shorter += after.through < before.through
        self.direct_words += before.through - k
        self.correct_words += after.through - k
        self.wrong += after.reason == "wrong"
        self.early += after.reason == "early"
        self.overlong += after.reason == "overlong"
        self.passes += after.reason == "pass"
        self.limit += after.reason == "limit"
        self.repeated += after.calls > 1
        self.calls += after.calls

    def compare(self, *, changed: bool, immediate: bool) -> None:
        """Compare proposals when both complete responses are visible."""
        self._changed += changed
        self._first += immediate

    def result(self, *, stability: bool) -> dict[str, int]:
        """Keep the original denominators, including all unsuccessful stops."""
        self._end()
        if self.exact != self.direct + self.gains - self.losses:
            raise ValueError("Unpaired change")
        if self.n != sum(
            (self.exact, self.wrong, self.early, self.overlong, self.passes, self.limit)
        ):
            raise ValueError("Unclassified stops")
        out = {k: getattr(self, k) for k in self.__slots__ if not k.startswith("_")}
        if stability:
            del out["calls"], out["repeated"]
            out.update(changed=self._changed, first_changed=self._first)
        return out


def cohorts(sample: Roster, k: int, truth: Found) -> Iterator[str]:
    """Separate autonomous starts from nonempty supplied beginnings."""
    p = sample.page
    if not k:
        yield "blank"
        for key in ("new", "new_clear", "new_clear_three_words", "first_form", "clear"):
            if key in sample.labels:
                yield key
        return
    if k == len(p.label):
        yield "terminal"
        return
    yield "supplied"
    if k == 1:
        yield "one_given"
    if truth.fresh() and k + 2 <= len(p.label):
        yield "unseen_two_up"
        if p.shared == "clear":
            yield "unseen_two_up_clear"


class Experiment:
    """Reuse one legal request for every path that reaches the same visible row."""

    def __init__(self, folder: Path, split: str, *, pilot: bool) -> None:
        """Read and align a full reference panel."""
        self.split = split
        self.pages = list(read_pages(split, pilot=pilot))
        full = records(folder / f"{split}.truth.tsv", self.pages)
        self.samples = roster(self.pages, full)
        self.tails = list(suffixes(folder / f"{split}.truth.prefix.tsv", self.pages))
        self.rolling: list[Row] = []
        self.stable: list[Row] = []
        self.inputs: list[Row] = []

    def observe(self, path: Path, other: Path | None = None, alias: str = "") -> None:
        """Score every issued question on its own and after each chosen interval."""
        name = alias or rule(path, self.split)
        other = other or path.with_name(f"{self.split}.{name}.prefix.tsv")
        self.inputs.append(
            {"writer": name, "blank": file_digest(path), "prefix": file_digest(other)}
        )
        ordinary = read(path, self.pages)
        continuations = read(other, self.pages, partial=True)
        tails = iter(self.tails)
        fixed = defaultdict(Summary)
        dynamic = defaultdict(Summary)
        for r, initial in zip(self.samples, ordinary, strict=True):
            y = r.page.label
            answers = [initial, *(next(continuations) for _ in y)]
            exposure = [r.record.whole, *(next(tails) for _ in y)]
            if not r.page.paired():
                continue
            i = r.page.ordinal
            stops = direct(y, answers)
            for mode, k, a, b in changes(answers, stops):
                part = "terminal" if k == len(y) else "real"
                for key in (mode, mode + "_" + part):
                    group = fixed[key]
                    group.add(i, k, first(y, k, a), stops[k])
                    group.compare(changed=a != b, immediate=a.first() != b.first())
            groups = [tuple(cohorts(r, k, v)) for k, v in enumerate(exposure)]
            for width in WIDTHS:
                for k, outcome in enumerate(resume(stops, width)):
                    for key in groups[k]:
                        dynamic[(width, key)].add(i, k, stops[k], outcome)
        if next(continuations, None) is not None or next(tails, None) is not None:
            raise ValueError("Unconsumed input")
        for key, group in sorted(fixed.items()):
            self.stable.append(
                {"writer": name, "group": key, **group.result(stability=True)}
            )
        for (width, key), group in sorted(dynamic.items()):
            self.rolling.append(
                {
                    "writer": name,
                    "width": width,
                    "group": key,
                    **group.result(stability=False),
                }
            )
        base = dynamic[(1, "blank")]
        print(
            name,
            base.n,
            "starts,",
            base.direct,
            "direct,",
            base.exact,
            "word by word",
            flush=True,
        )


def paired(source: Path, split: str) -> list[Path]:
    """Use every original writer appearing in both standard manifests."""
    blanks, tails = (
        verify(source / f"{split}.{mode}.sha256") for mode in ("blank", "prefix")
    )
    out = []
    for path in sorted(blanks):
        if path.parent != source.resolve() or not path.name.endswith(".blank.tsv"):
            continue
        pair = path.with_name(f"{split}.{rule(path, split)}.prefix.tsv")
        if pair in tails:
            out.append(path)
    if not out:
        raise ValueError("No corresponding ledgers")
    return out


def run(split: str, files: Sequence[Path], batch: str, *, pilot: bool) -> None:
    """Separate the primary panel and additional comparisons."""
    folder = location(split, pilot=pilot)
    source = DATA / "write" / "pilot" if pilot else DATA / "write"
    if (bool(files) != bool(batch) and batch != "selected") or (
        batch and not batch.isidentifier()
    ):
        raise ValueError("Specify extra files and their batch label together")
    study = Experiment(folder, split, pilot=pilot)
    if batch == "selected":
        if files:
            raise ValueError("The selected panel derives from the development choices")
        for route in bound(source, split):
            study.observe(*route.paths(source, split), alias=route.name)
    else:
        for path in files or paired(source, split):
            study.observe(path)
    name = f"{split}.{batch}" if batch else split
    base = folder / "resume"
    base.mkdir(exist_ok=True)
    for report in ("inputs", "rolling", "stable"):
        publish(base / f"{name}.{report}.tsv", getattr(study, report))


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("files", nargs="*", type=Path)
    cmd.add_argument("--pilot", action="store_true")
    cmd.add_argument("--batch", default="")
    args = cmd.parse_args()
    run(args.split, args.files, args.batch, pilot=args.pilot)
