"""Locate the unsupported pair at the first decision that changed the answer."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.reading.design import ORIGINAL, Pair, shift
from ai.training.prose.free.echo.reading.evidence import check
from ai.training.prose.free.reading.material import SHORT

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.design import Panel, Trial
    from ai.training.prose.free.reading.material import Answer, Words


class Step(NamedTuple):
    """Zero means that the choice did not name a training address."""

    via: str
    origin: int
    words: Words


class Change(NamedTuple):
    """One pair, one changed step and the two recorded sources at that point."""

    offset: int
    pair: Pair
    old: Step
    new: Step

    def sites(self) -> str:
        """Describe named training origins without inferring the source of a claim."""
        if self.old.origin and self.new.origin:
            return "same" if self.old.origin == self.new.origin else "different"
        if self.old.origin:
            return "old_only"
        return "new_only" if self.new.origin else "neither"


type Changes = dict[tuple[str, int], Change]


def rejected(hits: str, before: Answer, after: Answer, offset: int) -> Pair:
    """Check every logged placement and take the first missing displacement."""
    candidates = []
    for entry in hits.split():
        start, distance, *flags = map(int, entry.split(","))
        pair = Pair(start - distance, start)
        if (
            len(flags) != 12
            or set(flags) - {0, 1}
            or not 0 <= pair.first < pair.second
            or not offset < start + SHORT <= min(offset + SHORT, len(before.words))
            or not pair.kept(before.words, before.words)
        ):
            raise ValueError("Incorrect repetition in decision ledger")
        # Each source reports seen, any, exact, near, halves and literal.
        if not flags[2] and not flags[8]:
            if pair.kept(before.words, after.words):
                raise ValueError("Unsupported repetition still in the accepted offer")
            candidates.append(pair)
    if not candidates:
        raise ValueError("Changed step has no rejected displacement")
    return min(candidates, key=lambda p: (p.second, -p.first))


def proposals(
    folder: Path, trials: dict[int, Trial], offsets: dict[int, int], method: str
) -> dict[int, Step]:
    """Check the actual words, including End, in both first divergent steps."""
    path = folder / f"{method}.steps.tsv"
    check(path, folder / "issued.sha256")
    result = {}
    with path.open(encoding="ascii", newline="") as stream:
        for row in csv.reader(stream, delimiter="\t"):
            n, offset = int(row[0]), int(row[1])
            if offsets.get(n) != offset:
                continue
            answer = trials[n].forms[method].answer
            words = answer.words + ((0,) if answer.stop == "End" else ())
            step = Step(row[2], int(row[3]), tuple(map(int, row[8].split())))
            if (
                n in result
                or int(row[7]) != len(step.words)
                or step.words != words[offset : offset + SHORT]
            ):
                raise ValueError(("Inconsistent decision", method, n))
            result[n] = step
    if trials.keys() != result.keys():
        raise ValueError("Missing first divergent step")
    return result


def switches(root: Path, panels: list[Panel]) -> Changes:
    """Verify one signed rejection for each reply that diverged from the original."""
    result = {}
    for panel in panels:
        group, sample = panel.name.split(".")
        if sample != "repeat":
            continue
        folder = root / group
        trials = {
            t.q.n: t for t in panel.cases if t.forms[ORIGINAL] != t.forms["signed"]
        }
        offsets = {
            n: shift(t.forms[ORIGINAL].answer, t.forms["signed"].answer)
            for n, t in trials.items()
        }
        old = proposals(folder, trials, offsets, ORIGINAL)
        new = proposals(folder, trials, offsets, "signed")
        path = folder / "declines.tsv"
        check(path, folder / "issued.sha256")
        seen = set()
        with path.open(encoding="ascii", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                n = int(row["n"])
                if row["tag"] != "signed" or row["changed"] != "1" or n in seen:
                    continue
                seen.add(n)
                offset = int(row["offset"])
                rejected_step = Step(
                    row["via"],
                    int(row["origin"]),
                    tuple(map(int, row["before"].split())),
                )
                if (
                    offsets.get(n) != offset
                    or row["retained"] != "0"
                    or row["cause"] != "signed"
                    or row["after_via"] != new[n].via
                    or rejected_step != old[n]
                ):
                    raise ValueError(("Inconsistent first rejection", n))
                forms = trials[n].forms
                pair = rejected(
                    row["hits"], forms[ORIGINAL].answer, forms["signed"].answer, offset
                )
                result[(panel.name, n)] = Change(offset, pair, old[n], new[n])
        if seen != trials.keys():
            raise ValueError("Missing change in decisions")
    return result
