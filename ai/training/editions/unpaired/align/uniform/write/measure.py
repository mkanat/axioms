"""Score the supplemental ledgers beside verified forecasts from the main study."""

from __future__ import annotations

import argparse
import filecmp
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, override

from ai.training.editions.unpaired.align.uniform.write.issue import (
    ARMS,
    BASE,
    PAIRS,
    jobs,
)
from ai.training.editions.unpaired.cohort import OUT
from ai.training.editions.unpaired.recovery import table
from ai.training.editions.unpaired.report import Contrast, Reading, combined, label
from ai.training.editions.unpaired.seal import checksum
from ai.training.editions.unpaired.write.reference import PANELS, Key
from ai.training.editions.unpaired.write.run import OUT as LEDGERS
from ai.training.editions.unpaired.write.run import WRITERS, Job
from ai.training.editions.unpaired.write.score import read

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.write.score import Results

ORIGINAL = {
    "main_first": "first",
    "main_second": "second",
    "main_order": "order",
    "oracle": "oracle",
}
CONDITIONS = (*ARMS, *ORIGINAL)
FOCUS = "second"
REPORT = (*CONDITIONS, *(label(FOCUS, w) for w in WRITERS if w != "strong"))
SELECTED = (
    "six",
    "hard",
    "new",
    "start_full",
    "start_two_new",
    "k6_full",
    "k6_two_new",
)


def contrasts() -> Iterator[tuple[str, str]]:
    """Compare the focus and six further pairs without choosing by test score."""
    for method in REPORT:
        if method != FOCUS:
            yield FOCUS, method
    yield "quota_second", "quota_first"
    yield "quota_second", "quota_main"
    yield "screened", "main_flat"
    yield "first", "main_order"
    yield "main_second", "main_first"
    yield "normalized", "main_second"


@dataclass(frozen=True)
class Review(Job):
    """Look up the comparison ledgers in place, leaving their files untouched."""

    official: Path

    @override
    def ledger(self, name: str) -> Path:
        """Separate the trial and main publications by name."""
        if name in ORIGINAL:
            return self.official / f"{ORIGINAL[name]}.tsv"
        return super().ledger(name)


def check(manifest: Path, files: Iterable[Path]) -> None:
    """Require one matching record for each input used."""
    records = Counter(manifest.read_text(encoding="utf-8").splitlines())
    for path in files:
        if records[checksum(path)] != 1:
            raise ValueError(f"Missing or changed evidence in {manifest} for {path}")


def repeated(local: Job, published: Review) -> None:
    """Every untrimmed sample must reproduce the original ledger byte for byte."""
    full = False
    for key in ("main", "first", "second"):
        original = published.train("second") if key == "main" else local.train(key)
        sample = "quota_" + key
        if filecmp.cmp(original, local.train(sample), shallow=False):
            full = True
            name = "main_second" if key == "main" else key
            if not filecmp.cmp(
                published.ledger(name), local.ledger(sample), shallow=False
            ):
                raise ValueError("Repeated writer input gave different answers")
    if not full:
        raise ValueError("Expected a full-length quota sample")


def verified(pair: str, cohort: Path, base: Path, ledgers: Path) -> list[Review]:
    """Validate both directions before opening answers in either one."""
    local = base / pair / "write"
    tasks = jobs(pair, local)
    check(local / "issued.sha256", (t.out / "forecasts.sha256" for t in tasks))
    stage = "pilot" if pair == "bbe-ylt" else "test"
    result = []
    for job in tasks:
        original = ledgers / job.direction
        root = cohort / job.direction
        prompts = root / "requests.tsv"
        manifest = original / "forecasts.sha256"
        check(
            cohort / f"{stage}.issued.sha256",
            (manifest, root / "positions.tsv", root / "evaluation.tsv"),
        )
        main = [prompts]
        for name in ORIGINAL.values():
            main.extend((root / "pairs" / f"{name}.tsv", original / f"{name}.tsv"))
        check(manifest, main)
        new = [prompts]
        for name in ARMS:
            new.extend((job.train(name), job.ledger(name)))
        check(job.out / "forecasts.sha256", new)
        review = Review(job.direction, root, job.out, CONDITIONS, original)
        repeated(job, review)
        result.append(review)
    return result


def contrast(a: int, b: int, available: int) -> Contrast:
    """Compare exact hits on the very same openings."""
    x, y = a & available, b & available
    result = Contrast(
        available.bit_count(),
        x.bit_count(),
        y.bit_count(),
        (x & ~y).bit_count(),
        (y & ~x).bit_count(),
    )
    result.check()
    return result


def tally(key: Key, results: Results) -> Reading:
    """Use the original writer's masks for each scoring extent and book."""
    chosen = {
        label(c, w): r for (c, w), r in results.items() if c == FOCUS or w == "strong"
    }
    if set(chosen) != set(REPORT):
        raise ValueError("Incomplete forecast set")
    totals: Counter[tuple[str, str]] = Counter()
    different: Counter[tuple[str, str]] = Counter()
    paired = {}
    for panel, level in PANELS.items():
        available = key.panels[panel]
        totals[("available", panel)] = available.bit_count()
        for name, r in chosen.items():
            totals[(name, panel)] = (r.exact[level] & available).bit_count()
            different[(name, panel)] = (r.differ[level] & available).bit_count()
        if panel in SELECTED:
            for book, rows in key.books.items():
                for a, b in contrasts():
                    paired[(book, panel, a, b)] = contrast(
                        chosen[a].exact[level], chosen[b].exact[level], available & rows
                    )
    return Reading(tuple(key.books), totals, paired, different)


def measure(
    pair: str, cohort: Path = OUT, base: Path = BASE, ledgers: Path = LEDGERS
) -> None:
    """Keep direction counts and pool both directions before comparing books."""
    destination = base / pair / "write"
    records = {}
    for job in verified(pair, cohort, base, ledgers):
        key = Key.read(job)
        records[job.direction] = tally(key, read(job, key, FOCUS))
    groups = {name: [r] for name, r in records.items()}
    groups["pilot" if pair == "bbe-ylt" else "fresh"] = list(records.values())
    totals: list[tuple[object, ...]] = []
    paired: list[tuple[object, ...]] = []
    for title, group in groups.items():
        for name in ("available", *REPORT):
            counts = [sum(r.totals[(name, p)] for r in group) for p in PANELS]
            totals.append((title, name, *counts))
        for panel in SELECTED:
            for a, b in contrasts():
                paired.append((title, panel, a, b, *combined(group, panel, a, b)))
    table(destination / "totals.tsv", ("direction", "method", *PANELS), totals)
    table(
        destination / "paired.tsv",
        (
            "direction",
            "panel",
            "method",
            "baseline",
            "n",
            "exact",
            "other",
            "gains",
            "losses",
            "different",
            "directions_up",
            "directions_down",
            "books",
            "books_up",
            "books_down",
        ),
        paired,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", choices=PAIRS)
    measure(parser.parse_args().pair)
