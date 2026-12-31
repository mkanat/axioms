"""Build a one-to-one roster from several independent reciprocal alignments."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
from array import array
from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.align import addition, compare, exchange, ledger, prepare, score

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

PRIMARY = (
    "places",
    "start",
    "numbers",
    "uppercase",
    "bag",
    "single",
    "same_order",
    "seldom",
    "pair",
)
ORDERS = {
    "main": PRIMARY,
    "reverse": ("places", *reversed(PRIMARY[1:])),
    "start_first": ("start", "places", *PRIMARY[2:]),
}
MORE = {"transfer": tuple(exchange.TRIALS), "addition": tuple(addition.RULES)}
MODES = ("visible", "hidden")
type Pair = tuple[int, int]


def mutual(
    en: memoryview[int], simple: memoryview[int], stride: int, k: int
) -> Iterator[Pair]:
    """Retain all unique reciprocal choices, even outside the current split."""
    if len(en) != len(simple) or len(en) % stride:
        raise ValueError("Only matching pool sizes are supported")
    for j in range(len(simple) // stride):
        a = j * stride + 3 * k
        if simple[a + 2] != 1:
            continue
        i = simple[a + 1]
        b = i * stride + 3 * k
        if en[b + 2] == 1 and en[b + 1] == j:
            yield i, j


class Roster:
    """Each endpoint can belong to one confirmed match at most."""

    def __init__(self, n: int) -> None:
        """Keep one reservation bit for each paragraph in either pile."""
        self.left = bytearray(n)
        self.right = bytearray(n)

    def accept(
        self, pairs: Iterable[Pair], *, independent: bool = False
    ) -> Iterator[Pair]:
        """Leave the earlier roster unchanged in independent single-step trials."""
        for i, j in pairs:
            if not self.left[i] and not self.right[j]:
                if not independent:
                    self.left[i] = 1
                    self.right[j] = 1
                yield i, j


def save(path: Path, pairs: Iterable[Pair]) -> None:
    """Store just the two shuffled ordinals for each accepted pair."""
    raw = array("I", itertools.chain.from_iterable(pairs))
    with path.open("wb") as f:
        raw.tofile(f)


def phase(folder: Path, out: Path, mode: str, *, extra: bool) -> None:
    """Read only the already anonymous ballot streams."""
    a = compare.little(folder / "out" / f"{mode}.en")
    b = compare.little(folder / "out" / f"{mode}.simple")
    candidates: dict[str, array[int]] = {}
    for rule in PRIMARY:
        ballots = mutual(a, b, ledger.FIELDS, ledger.METHODS.index(rule))
        candidates[rule] = array("I", itertools.chain.from_iterable(ballots))
    for procedure, order in ORDERS.items():
        roster = Roster(len(a) // ledger.FIELDS)
        for rule in order:
            pairs = itertools.batched(candidates[rule], 2)
            save(
                out / f"{mode}.{procedure}.{rule}",
                roster.accept((x, y) for x, y in pairs),
            )
        if procedure == "main" and extra:
            for stage, alternatives in MORE.items():
                for rule in alternatives:
                    if rule == "original":
                        continue
                    stem = f"{mode}.{rule}"
                    en = compare.little(folder / stage / f"{stem}.en")
                    simple = compare.little(folder / stage / f"{stem}.simple")
                    accepted = roster.accept(mutual(en, simple, 3, 0), independent=True)
                    save(out / f"{mode}.{stage}.{rule}", accepted)


def issue(folder: Path, *, extra: bool) -> None:
    """Record every selection and its checksum before opening the ordering keys."""
    dst = folder / "sequence"
    dst.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=folder) as d:
        temp = Path(d)
        for mode in MODES:
            phase(folder, temp, mode, extra=extra)
        with (temp / "results.sha256").open("w", encoding="utf-8") as f:
            for path in sorted(temp.iterdir()):
                if path.name == "results.sha256":
                    continue
                with path.open("rb") as data:
                    digest = hashlib.file_digest(data, "sha256").hexdigest()
                print(digest, dst / path.name, sep="  ", file=f)
        for path in temp.iterdir():
            path.replace(dst / path.name)


@dataclass(slots=True)
class Totals:
    """Keep cumulative reservations alongside the stage immediately supplying them."""

    n: int = 0
    before: int = 0
    reserved: int = 0
    hit: int = 0
    after: int = 0
    added: int = 0
    added_hit: int = 0
    gain: int = 0
    loss: int = 0

    def reserve(self, *, old: bool, right: bool) -> None:
        """Compare a newly confirmed decision with the earlier unconfirmed choice."""
        self.reserved += 1
        self.hit += right
        self.after += int(right) - int(old)
        self.added += 1
        self.added_hit += right
        self.gain += right and not old
        self.loss += old and not right

    def advance(self) -> Totals:
        """Start a new step, preserving previously occupied places."""
        return replace(self, added=0, added_hit=0, gain=0, loss=0)


type Key = tuple[str, str, str]
type State = dict[Key, Totals]
type Panels = dict[prepare.Name, tuple[str, ...]]


class Assessment:
    """Use original ordinals to score the saved trajectories in both directions."""

    def __init__(self, folder: Path, part: str, mode: str, panels: Panels) -> None:
        """Keep the initial unrestricted answers for comparison after every stage."""
        self.root = folder / "sequence"
        self.mode = mode
        self.part = part
        self.panels = panels
        self.book = ledger.Book(folder, mode)
        self.initial: defaultdict[Key, Totals] = defaultdict(Totals)
        self.old: dict[str, bytearray] = {}
        self.accepted: dict[int, int] = {}
        for lang, other in (("simple", "en"), ("en", "simple")):
            flags = bytearray(len(self.book.names[lang]))
            self.old[lang] = flags
            for q, key in enumerate(self.book.names[lang]):
                if key.part != self.part:
                    continue
                answer = ledger.request(self.book.votes[lang], q, 0)
                right = (
                    answer.row != ledger.MISSING
                    and self.book.names[other][answer.row] == key
                )
                flags[q] = int(right)
                for condition in self.groups(key):
                    total = self.initial[(key.cohort, lang, condition)]
                    total.n += 1
                    total.before += right
                    total.after += right

    def groups(self, key: prepare.Name) -> tuple[str, ...]:
        """Use the broad group in training and separate diagnoses otherwise."""
        return self.panels[key] if self.panels else ("all",)

    def assessment(self, stage: str, rule: str, previous: State) -> State:
        """Report a new pair on the side of every active endpoint."""
        current = {key: row.advance() for key, row in previous.items()}
        values = compare.little(self.root / f"{self.mode}.{stage}.{rule}")
        for i, j in itertools.batched(values, 2):
            if stage == "main" and self.part == "train":
                self.accepted[i] = j
            ordinary = self.book.names["en"][i]
            simple = self.book.names["simple"][j]
            for lang, key, index in (("en", ordinary, i), ("simple", simple, j)):
                if key.part != self.part:
                    continue
                for label in self.groups(key):
                    current[(key.cohort, lang, label)].reserve(
                        old=bool(self.old[lang][index]), right=ordinary == simple
                    )
        return current

    def run(self) -> Iterator[tuple[str, int, str, State]]:
        """Start each extra trial afresh from the literal roster."""
        for procedure, steps in ORDERS.items():
            held = self.initial
            for k, rule in enumerate(steps, 1):
                held = self.assessment(procedure, rule, held)
                yield procedure, k, rule, held
            if procedure == "main" and self.part != "train":
                for stage, rules in MORE.items():
                    for rule in rules:
                        if rule != "original":
                            yield (
                                stage,
                                len(steps) + 1,
                                rule,
                                self.assessment(stage, rule, held),
                            )

    def export(self, work: Path) -> None:
        """Retain the equal-title subset for the downstream writing control."""
        suffix = ".hidden" if self.mode == "hidden" else ""
        path = work / f"train.sequence{suffix}.pairs.tsv"
        if len(self.accepted) != len(set(self.accepted.values())):
            raise ValueError("Repeated endpoint")
        with path.open("w", encoding="ascii") as out:
            for i in ledger.ordered(self.book.names["en"], "train"):
                q = self.book.names["en"][i]
                if q.cohort != "same":
                    continue
                j = self.accepted.get(i)
                target = self.book.names["simple"][j] if j is not None else None
                if target is None or target.cohort != "same":
                    print(q.row, -1, 0, 0, 0, sep="\t", file=out)
                else:
                    strict = self.book.nomination(i, "en", 0).strict
                    print(q.row, target.row, 1, 1, strict, sep="\t", file=out)


def grade(part: str, panels: Panels, work: Path) -> None:
    """Score the ordered choices, then issue the training-only exports."""
    folder = work / part
    compare.check(folder, "sequence")
    with (folder / "sequence.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "projection",
                "cohort",
                "from",
                "group",
                "procedure",
                "step",
                "rule",
                *asdict(Totals()),
            ]
        )
        for mode in MODES:
            assessment = Assessment(folder, part, mode, panels)
            for stage, k, rule, state in assessment.run():
                for label, row in sorted(state.items()):
                    w.writerow([mode, *label, stage, k, rule, *asdict(row).values()])
            if part == "train":
                assessment.export(work)


def run(part: str, data: Path = prepare.DATA, work: Path = prepare.WORK) -> None:
    """Integrate the reciprocal nominees and keep all other decisions unchanged."""
    issue(work / part, extra=part != "train")
    grade(part, {} if part == "train" else score.inputs(part, data), work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS)
    run(parser.parse_args().part)
