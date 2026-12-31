"""Retain aggregate checks and denominators without publishing raw article text."""

from __future__ import annotations

import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from shutil import copyfile
from typing import TYPE_CHECKING

from ai.training.prose.combined.chains import audit, examples, interval
from ai.training.prose.combined.chains.run import check, parse, records

if TYPE_CHECKING:
    from ai.training.prose.combined.chains.run import Case

PUBLIC = (
    "runs",
    "paired",
    "reopen",
    "echo",
    "ends",
    "longest",
    "first",
    "words",
    "density",
    "exposure",
    "absence",
    "revision",
    "cycles",
    "required",
    "twelve",
    "links",
    "adjacent",
    "adaptive",
    "adaptive_pairs",
    "reach",
    "retain",
    "pieces",
    "single",
    "interval",
    "interval_widths",
)
PRIVATE = (
    "events.tsv",
    "cases.tsv",
    "piece_rows.tsv",
    "interval_rows.tsv",
    "sample.tsv",
    "adaptive_sample.tsv",
    "reach_sample.tsv",
    "width_sample.tsv",
    "generated.jsonl",
    "live.tsv",
)
DETAILS = ("drafts", "steps", "compared", "short_end", "twelve", "at_limit")


def digest(data: Case, dest: Path) -> None:
    """Keep checksums for the private ledgers so a repeat can be compared."""
    with (dest / "checks.sha256").open("w", encoding="ascii") as manifest:
        for name in PRIVATE:
            path = data.out / name
            with path.open("rb") as stream:
                result = hashlib.file_digest(stream, "sha256")
            print(result.hexdigest(), path, sep="  ", file=manifest)


def live(data: Case, dest: Path) -> None:
    """Separate systematic prompts from the deliberately selected checks."""
    observed: defaultdict[str, Counter[str]] = defaultdict(Counter)
    cases: defaultdict[str, set[int]] = defaultdict(set)
    all_routes = {
        row["writer"]
        for name in ("runs", "adaptive")
        for row in records(data.out / f"{name}.tsv")
    }
    by_prompt: defaultdict[int, set[str]] = defaultdict(set)
    for r in records(data.out / "live.tsv"):
        n = int(r["number"])
        by_prompt[n].add(r["route"])
        category = "fixed" if r["group"] == "fixed" else "extra"
        cases[category].add(n)
        t = observed[category]
        t["drafts"] += 1
        t["steps"] += int(r["moves"])
        t["compared"] += int(r["compared"])
        t["short_end"] += r["reason"] == "4" and 0 < int(r["matched"]) < 6
        t["twelve"] += int(r["matched"]) >= 12
        t["at_limit"] += r["reason"] == "5"
    if not by_prompt or any(m != all_routes for m in by_prompt.values()):
        raise ValueError("Missing free trajectories")
    with (dest / "checks.tsv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(("sample", "prompts", *DETAILS))
        for name in ("fixed", "extra"):
            t = observed[name]
            if t["drafts"] != len(all_routes) * len(cases[name]):
                raise ValueError("Repeated free trajectory")
            writer.writerow((name, len(cases[name]), *(t[k] for k in DETAILS)))


def publish(data: Case) -> None:
    """Copy just the summary tables of a fully checked partition."""
    if not data.extra:
        raise ValueError("Use the expanded comparison with --corroborate")
    dest = (
        data.out / "summary"
        if data.pilot
        else Path(__file__).parent / "results" / data.split
    )
    dest.mkdir(parents=True, exist_ok=True)
    check(data, data.out)
    audit.totals(data)
    audit.bands(data)
    audit.ceiling(data)
    audit.release(data)
    audit.gains(data)
    audit.fresh(data)
    audit.cycles(data)
    audit.turns(data)
    audit.pairs(data)
    interval.check(data, data.out)
    digest(data, dest)
    live(data, dest)
    examples.summary(data, dest / "examples.tsv")
    for tag in PUBLIC:
        path = data.out / (tag + ".tsv")
        copyfile(path, dest / path.name)


if __name__ == "__main__":
    publish(parse(__doc__))
