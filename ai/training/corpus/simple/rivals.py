"""Oppose exact Mass of the title to a different title with a shared item."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.prepare import ROOT
from ai.training.corpus.simple.pair import (
    EVALUATION,
    TRAINING,
    Pair,
    entities,
    retained,
    split,
    titles,
)
from ai.training.corpus.simple.prepare import selected_leads
from ai.training.corpus.simple.source import DEST, ROSTER

if TYPE_CHECKING:
    from collections.abc import Iterable

TARGET = DEST / "different"


class Rival(NamedTuple):
    """A page with a literally matching title and an independently conflicting item."""

    page: int
    item: int
    part: str
    ordinal: int
    paired: bool

    def field(self) -> str:
        """Use ordinals of the respective source corpus on each side."""
        return f"{self.page}\tQ{self.item}\t{self.part}\t{self.ordinal}\t{int(self.paired)}"


class Opponents(NamedTuple):
    """Preserve candidate addresses without storing any text in the lookup."""

    en: dict[str, Rival]
    simple: dict[str, Rival]
    totals: Counter[str]


def pages(part: str) -> list[Pair]:
    """Read only metadata belonging to this release."""
    with (TARGET / f"{part}.meta").open(encoding="utf-8") as f:
        return [Pair.read(s) for s in f]


def choices(
    records: dict[str, list[Pair]],
    source: Path = DEST,
    labels: Path = ROOT / "descriptions",
    leads: Path = encyclopedia.DEST,
) -> Opponents:
    """Ask how often the same title offers a known rival under the frozen cuts."""
    simple = {
        p.simple_title: Rival(p.simple, p.item, part, i, paired=True)
        for part, pairs in records.items()
        for i, p in enumerate(pairs)
    }
    matched = {p.en for pairs in records.values() for p in pairs}
    candidates = {p: t for p, t in titles(source / "en.titles") if t in simple}
    assigned = {p: q for p, q in entities(labels) if p in candidates}
    wanted = set(assigned.values())
    support = Counter(q for _, q in entities(labels) if q in wanted)
    locations = retained(leads, set(assigned))
    english: dict[str, Rival] = {}
    totals: Counter[str] = Counter()
    totals["exact"] = len(candidates)
    totals["linked"] = len(assigned)
    for p, (_, i) in locations.items():
        q = assigned[p]
        if support[q] == 1:
            title = candidates[p]
            if title in english:
                raise ValueError("Repeated matching title")
            english[title] = Rival(p, q, split(p), i, p in matched)
    totals["unique_retained"] = len(english)
    return Opponents(english, simple, totals)


def eligible(candidate: Rival | None, part: str, item: int) -> Rival | None:
    """Admit only the training portion or this very split and require a different item."""
    if candidate and candidate.part in {"train", part} and candidate.item != item:
        return candidate
    return None


def probes(
    rows: Iterable[Pair], choices: Opponents, part: str
) -> tuple[list[Rival | None], list[Rival | None]]:
    """Select each side independently of the prose."""
    en = []
    simple = []
    for p in rows:
        if p.part != part or p.cohort != "different":
            raise ValueError("Unexpected page cohort")
        en.append(eligible(choices.en.get(p.simple_title), part, p.item))
        simple.append(eligible(choices.simple.get(p.en_title), part, p.item))
    return en, simple


def ordinary(
    rows: Iterable[Rival | None], path: Path = encyclopedia.DEST
) -> dict[int, bytes]:
    """Project all desired ordinary introductions from the same archived source in one pass."""
    pages: dict[str, dict[int, int]] = {}
    for r in rows:
        if r:
            part = encyclopedia.split(str(r.page))
            items = pages.setdefault(part, {})
            if items.setdefault(r.ordinal, r.page) != r.page:
                raise ValueError("Repeated ordinal with different page")
    out: dict[int, bytes] = {}
    for part, wanted in pages.items():
        out.update(selected_leads(wanted, path, part))
    return out


def simpler(rows: list[Rival | None]) -> list[bytes]:
    """Use only counterparts in the available paired different-title set."""
    lines = {
        p: (TARGET / f"{p}.simple.txt").read_bytes().splitlines(keepends=True)
        for p in {r.part for r in rows if r}
    }
    return [lines[r.part][r.ordinal] if r else b"\n" for r in rows]


def publish(
    part: str, name: str, rows: list[Rival | None], english: dict[int, bytes]
) -> None:
    """Keep missing cases as blank lines and store addresses separately."""
    with TemporaryDirectory(dir=TARGET) as tmp:
        prefix = f"{part}.rival.{name}"
        text = Path(tmp) / f"{prefix}.txt"
        meta = Path(tmp) / f"{prefix}.meta"
        lines = (
            [(english[r.page] if r else b"") + b"\n" for r in rows]
            if name == "en"
            else simpler(rows)
        )
        with text.open("wb") as f:
            f.writelines(lines)
        with meta.open("w", encoding="ascii") as m:
            m.writelines((r.field() if r else "") + "\n" for r in rows)
        for path in (text, meta):
            path.replace(TARGET / path.name)
    print(
        part,
        name,
        sum(bool(r) for r in rows),
        "rivals",
        sum(line != b"\n" for line in lines),
        "nonblank",
        flush=True,
    )


def run(parts: tuple[str, ...], *, counts_only: bool, roster: bool = False) -> None:
    """Allow reporting the number of available contrasts before writing any examples."""
    rows = {s: pages(s) for s in dict.fromkeys(("train", *parts))}
    opponents = choices(rows, labels=ROSTER if roster else ROOT / "descriptions")
    trials = {}
    for part in parts:
        en, simple = probes(rows[part], opponents, part)
        for name, group in (("en", en), ("simple", simple)):
            trials[(part, name)] = group
            k = f"{part}/{name}"
            opponents.totals[k] = sum(bool(r) for r in group)
            opponents.totals[k + "_paired"] = sum(bool(r and r.paired) for r in group)
    print(json.dumps(opponents.totals, sort_keys=True), flush=True)
    if not counts_only:
        english = ordinary(r for s in parts for r in trials[(s, "en")])
        for (part, name), group in trials.items():
            publish(part, name, group, english)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("development", "evaluation"))
    parser.add_argument("--counts-only", action="store_true")
    parser.add_argument("--roster", action="store_true")
    args = parser.parse_args()
    run(
        TRAINING if args.phase == "development" else EVALUATION,
        counts_only=args.counts_only,
        roster=args.roster,
    )
