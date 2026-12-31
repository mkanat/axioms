"""Sample different construction questions and issue anonymous, disjoint reading packets."""

from __future__ import annotations

import argparse
import hashlib
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes import certain, compose_score, echo, family
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import WORK
from ai.training.simple.shapes.sheet import trials

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.shapes.compose_score import Example
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.sheet import Trial
    from ai.training.simple.shapes.write import Answers

READERS = 3
PACKETS = 12
MAX_REFERENCE = 192
DIRECT = ("across", "conserve", "middle", "reference")


def key(*values: object) -> str:
    """Give each independent arm its own deterministic permutation."""
    text = "\t".join(("shape readings v1", *map(str, values)))
    return hashlib.sha256(text.encode()).hexdigest()[:16]


class Assignment(NamedTuple):
    """Name a sampling stratum and its requested unit count."""

    label: str
    direction: str
    count: int
    roles: tuple[str, ...]

    @property
    def split(self) -> bool:
        """Identify the single-unit source condition."""
        return self.direction == "split"


def design(*, large: bool) -> tuple[Assignment, ...]:
    """Allocate broad subjects first, then disjoint specialist and comparison groups."""
    return (
        Assignment("ordinary", "split", 24 if large else 12, DIRECT),
        Assignment("ordinary", "join", 24 if large else 12, DIRECT),
        Assignment(
            "moved",
            "join",
            12 if large else 4,
            ("inverse", "constant", "across", "middle"),
        ),
        Assignment(
            "composed",
            "split",
            20 if large else 8,
            ("early", "late", "early_signed", "late_signed", "fixed"),
        ),
        Assignment(
            "added",
            "split",
            15 if large else 8,
            ("copied", "position", "signed", "literal", "boundary"),
        ),
        Assignment(
            "direct",
            "split",
            15 if large else 8,
            ("copied", "position", "signed", "literal", "boundary"),
        ),
        Assignment(
            "repeated", "join", 12 if large else 6, ("copied", "boundary", "across")
        ),
        Assignment(
            "moved",
            "split",
            20 if large else 8,
            ("copy_last", "moved_signed", "global_mode", "across"),
        ),
        Assignment("complete", "split", 18 if large else 8, DIRECT),
        Assignment("complete", "join", 18 if large else 8, DIRECT),
    )


class PacketRow(NamedTuple):
    """Exactly what a reader sees. There is no page, method or reference indicator."""

    uid: str
    expected: int
    source: str
    output: str


class Index(NamedTuple):
    """Link equal texts to one candidate. Keep abstentions in the index."""

    case: str
    part: str
    group: str
    direction: str
    method: str
    uid: str


class Bundle(NamedTuple):
    """Keep decisions for the same subject together only during assignment."""

    transfer: Trial
    repetition: Trial
    composition: Example

    def qualifies(self, s: Assignment) -> bool:
        """Sample broad openings without filtering by target or writer availability."""
        p = self.transfer.article
        if not (p.issue_one if s.split else p.issue_two):
            return False
        if s.label == "ordinary":
            return True
        return p.clean and self.special(s)

    def special(self, s: Assignment) -> bool:
        """Sample a known complete pair or a specific source-side construction."""
        p = self.transfer.article
        repeated = self.repetition.responses(split=s.split)
        if s.label == "complete":
            trial = self.transfer
            return len(trial.places) == 1 and trial.places[0].complete(
                p.source(split=True), p.source(split=False)
            )
        if s.label == "moved":
            return self.transfer.responses(split=s.split)["signed"] is not None
        if s.label == "composed":
            return {"early", "late"} <= self.composition.split.keys()
        if repeated["shared"] is None:
            return False
        if s.label == "repeated":
            return True
        if s.label in {"added", "direct"}:
            return (repeated["separate"] is None) == (s.label == "added")
        raise ValueError(s.label)

    def actions(self, primary: Answers, *, split: bool) -> Answers:
        """Map only the methods read in the blind panel."""
        e = self.repetition.responses(split=split)
        f = self.transfer.responses(split=split)
        return {
            "across": primary["across"],
            "middle": primary["middle"],
            "conserve": primary["conserve"],
            "copied": e["copied"],
            "position": e["position"],
            "signed": e["signed"],
            "literal": e["literal"],
            "boundary": e["mark"],
            "inverse": f["signed"],
            "constant": f["fixed"],
            "copy_last": f["copy_last"],
            "moved_signed": f["signed"],
            "global_mode": f["global_mode"],
        }


def bundles(part: str, end: str) -> Iterator[Bundle]:
    """Check every manifest and reject a disagreement in supplied source order."""
    ordered = trials(part, end, mirror=False, roles=family.ROLES, folder=family.NAME)
    repeated = trials(part, end, mirror=False, roles=echo.ROLES, folder=echo.NAME)
    composed = compose_score.read(part, end, mirror=False)
    for x, y, z in zip(ordered, repeated, composed, strict=True):
        if x.article != y.article or y.article != z.page:
            raise ValueError("Unlike source texts")
        yield Bundle(x, y, z)


def select(part: str, end: str, *, large: bool) -> dict[str, Assignment]:
    """Keep one direction and stratum per subject across all arms."""
    proposals: dict[Assignment, list[str]] = defaultdict(list)
    if part == "prompts":
        groups: dict[str, list[str]] = defaultdict(list)
        for b in bundles(part, end):
            k = b.transfer.article.key
            groups[k.split("_", 1)[0]].append(k)
        plan: dict[str, Assignment] = {}
        if len(groups) != 4:
            raise ValueError("Missing authored topic")
        for label, keys in groups.items():
            if len(keys) != 24:
                raise ValueError(f"Incorrect authored count {label}")
            for order, k in enumerate(sorted(keys, key=lambda k: key("authored", k))):
                plan[k] = Assignment(
                    label, "split" if order < 12 else "join", 12, (*DIRECT, "foil")
                )
        return plan
    outline = design(large=large)
    for b in bundles(part, end):
        for spec in outline:
            if b.qualifies(spec):
                proposals[spec].append(b.transfer.article.key)
    plan = {}
    for spec in outline:
        order = sorted(
            proposals[spec],
            key=lambda k: key("sample", part, spec.label, spec.split, k),
        )
        chosen = [k for k in order if k not in plan][: spec.count]
        plan.update(dict.fromkeys(chosen, spec))
    return plan


def foil(x: Words, y: Words, data: Material) -> Words | None:
    """On invented examples only, exchange two different uncommon shared words."""
    eligible = [i for i, w in enumerate(y) if w in x and data.distinctive((w,))]
    if not eligible:
        return None
    i = eligible[0]
    for j in reversed(eligible):
        if y[i] != y[j]:
            result = list(y)
            result[i], result[j] = y[j], y[i]
            return tuple(result)
    return None


class Sample:
    """Record all assigned methods, presenting duplicate wordings only once per arm."""

    def __init__(self) -> None:
        """Separate the answer key from the anonymous reader input."""
        self.index: list[Index] = []
        self.items: dict[str, dict[str, PacketRow]] = {}

    def add(
        self, case: str, row: Index, question: tuple[Words, int], output: Words | None
    ) -> None:
        """Allow one submitted wording to be shared by multiple methods."""
        source, n = question
        uid = "-"
        if output:
            text = " ".join(output)
            uid = key("answer", case, n, text)
            item = PacketRow(uid, n, " ".join(source), text)
            bucket = self.items.setdefault(case, {})
            if bucket.setdefault(uid, item) != item:
                raise ValueError("Candidate collision")
        self.index.append(row._replace(uid=uid))

    def task(
        self, data: Material, b: Bundle, main: Trial, s: Assignment, part: str
    ) -> None:
        """Materialize all alternatives for one randomly selected question."""
        article = main.article
        case = key("case", part, article.key)
        if case in self.items:
            raise ValueError("Repeated subject")
        x = article.source(split=s.split)
        expected = 3 if s.label == "composed" else 2 if s.split else 1
        direction = "split" if s.split else "join"
        proposals = b.actions(main.responses(split=s.split), split=s.split)
        y = article.other(split=s.split)
        candidates: dict[str, Words | None] = {
            name: m.apply(x) if m is not None else None for name, m in proposals.items()
        }
        if s.label == "composed":
            candidates.update(b.composition.split)
        candidates["reference"] = y if y and len(y) <= MAX_REFERENCE else None
        if part == "prompts" and y:
            candidates["foil"] = foil(x, y, data)
        for method in s.roles:
            row = Index(case, part, s.label, direction, method, "-")
            z = candidates[method]
            if z and z.count(data.end) + 1 != expected:
                raise ValueError("Different requested count")
            self.add(
                case, row, ((*x, data.end), expected), (*z, data.end) if z else None
            )

    def cohort(self, data: Material, part: str, *, large: bool) -> None:
        """Verify selection against every source in a separately reopened ledger."""
        plan = select(part, data.end, large=large)
        direct = trials(
            part, data.end, mirror=False, roles=certain.ROLES, folder=certain.NAME
        )
        for b, t in zip(bundles(part, data.end), direct, strict=True):
            if t.article != b.transfer.article:
                raise ValueError("Different sources")
            if t.article.key in plan:
                self.task(data, b, t, plan.pop(t.article.key), part)
        if plan:
            raise ValueError("Missing selected rows")

    def packets(self, arm: int) -> list[list[PacketRow]]:
        """Balance packet lengths and never give one reader two answers to one question."""
        slots: list[list[PacketRow]] = [[] for _ in range(PACKETS)]
        for case in sorted(self.items, key=lambda c: key("order", arm, c)):
            candidates = sorted(
                self.items[case].values(), key=lambda r: key("item", arm, r.uid)
            )
            if len(candidates) > PACKETS:
                raise ValueError("Too few readers")
            where = sorted(
                range(PACKETS),
                key=lambda i: (len(slots[i]), key("packet", arm, case, i)),
            )
            for i, item in zip(where, candidates, strict=False):
                slots[i].append(item)
        for packet in slots:
            packet.sort(key=lambda r: key("presentation", arm, r.uid))
        return slots

    def save(self, folder: Path) -> None:
        """Seal each packet and the separate map before any reading begins."""
        folder.mkdir(parents=True, exist_ok=True)
        rows = folder / "mapping.tsv"
        with rows.open("w", encoding="utf-8") as out:
            print(*Index._fields, sep="\t", file=out)
            for x in self.index:
                print(*x, sep="\t", file=out)
        tables = [rows]
        for arm in range(READERS):
            for number, packet in enumerate(self.packets(arm)):
                path = folder / f"b{arm + 1}{number + 1:02}.tsv"
                with path.open("w", encoding="utf-8") as out:
                    print(*PacketRow._fields, sep="\t", file=out)
                    for r in packet:
                        print(*r, sep="\t", file=out)
                tables.append(path)
        with (folder / "packets.sha256").open("w", encoding="utf-8") as out:
            for path in tables:
                print(
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                    path.name,
                    sep="  ",
                    file=out,
                )
        print(
            folder,
            len(self.items),
            "cases",
            sum(map(len, self.items.values())),
            "wordings",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("pilot", "reading"))
    args = parser.parse_args()
    rows = Sample()
    material = load()
    if args.phase == "pilot":
        rows.cohort(material, "calibrate", large=True)
        rows.cohort(material, "dev", large=False)
    else:
        rows.cohort(material, "reserve", large=True)
        rows.cohort(material, "test", large=False)
        rows.cohort(material, "prompts", large=True)
    rows.save(WORK / args.phase)
