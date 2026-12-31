"""Recreate all marked ballots from raw pilot paragraphs and training article IDs."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.check.bounds import PACKED
from ai.training.prose.joint.gap.check.replay import (
    GAP,
    PILOT,
    Training,
    affordable,
    read,
)

from .proof import PROOF, Survey
from .votes import MODES, RECORD, Record, propose

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path
    from struct import Struct

    from ai.training.prose.joint.gap.check.replay import Words


EXCHANGE = GAP.parent / "exchange"
PILOT_FRAMES = EXCHANGE / "pilot"


class Raw(Training):
    """Read plain training paragraphs and assign source article IDs by row."""

    def __init__(self, rows: Sequence[tuple[str, ...]], pages: list[int]) -> None:
        """Recover training order with no dependence on the shared posting index."""
        super().__init__(rows)
        self.pages = pages
        self.starts = [2]
        for row in rows:
            self.starts.append(self.starts[-1] + len(row) + 1)
        if self.starts[-1] != len(self.text) or len(pages) != len(rows):
            raise ValueError("Inconsistent training pages")

    def page(self, address: int) -> int:
        """Use source article equality on the exact training row."""
        return self.pages[bisect_right(self.starts, address) - 1]

    def hits(self, key: Words) -> Sequence[int]:
        """Return all positions ending in the given sequence."""
        return self.index.get(key, [])


def load(path: Path, unpack: Struct) -> dict[int, bytes]:
    """Read the small pilot files in strictly increasing request order."""
    records = {}
    last = -1
    with path.open("rb") as f:
        while raw := f.read(unpack.size):
            i = unpack.unpack(raw)[0]
            if i <= last:
                raise ValueError(f"Duplicate or reversed rows in {path}")
            records[i] = raw
            last = i
    return records


def check(
    survey: Survey,
    tally: Counter[str],
    a: Record | None,
    data: tuple[bytes, bytes, bytes],
) -> None:
    """Verify all evidence, controls and issued labels, including absences."""
    record, reply, proof = data
    if not a:
        if record or reply or proof:
            raise ValueError("Unexpected transfer")
        return
    if RECORD.pack(*a) != record:
        actual = Record(*RECORD.unpack(record)) if record else None
        raise ValueError(f"Expected {a}, found {actual}")
    tally["marked"] += 1
    tally["more_than_one_site"] += a.n > 1
    tally["repeated_return"] += a.mask.bit_count() > 1
    tally["vote_tied"] += a.tied
    tally["different_winner"] += a.site != a.raw
    tally["pages"] += bool(a.varied & 1)
    tally["different_ys"] += bool(a.varied & 2)
    tally["entire_reply"] += a.exact_varied == 3
    tally["different_frequency_control"] += bool(a.other)
    tally["equal_frequency"] += a.other != 0 and a.frequency == a.alternative
    if a.varied == 3:
        tally["accepted"] += 1
        if PACKED.pack(a.request, *a.response(survey.source)) != reply:
            raise ValueError(f"Changed transfer at {a.request}")
        survey.check(a, proof, tally)
    elif reply or proof:
        raise ValueError(f"Weak transfer issued at {a.request}")


class Files:
    """Original evidence, proposals and support witnesses for one pilot mode."""

    def __init__(self, mode: str, data: Path = PILOT_FRAMES) -> None:
        """Require an exhaustive comparison with no unclaimed records."""
        self.mode = mode
        self.records = load(data / mode, RECORD)
        self.replies = load(data / (mode + ".replies"), PACKED)
        self.proofs = load(data / (mode + ".proof"), PROOF)
        self.tally: Counter[str] = Counter()

    def compare(self, i: int, expected: Record | None, survey: Survey) -> None:
        """Require all three records or a consistent absence for this request."""
        data = (
            self.records.pop(i, b""),
            self.replies.pop(i, b""),
            self.proofs.pop(i, b""),
        )
        check(survey, self.tally, expected, data)

    def report(self) -> None:
        """Reject extraneous records and summarize each type of check."""
        if self.records or self.replies or self.proofs:
            raise ValueError(f"Extra transfer data for {self.mode}")
        print(self.mode, *sorted(self.tally.items()))


def replay() -> None:
    """Compare each pilot opening using its complete visible prefix."""
    data = PILOT / "links"
    pages = [
        int(s) for s in (data / "train.ids").read_text(encoding="ascii").splitlines()
    ]
    train = Raw(list(read(data / "train.txt")), pages)
    survey = Survey(train)
    outputs = {mode: Files(mode) for mode in MODES}
    i = 0
    for row in read(data / "dev.txt"):
        q = train.encode(row)
        for cut in range(1, len(q) + 1):
            prefix = q[:cut]
            w = train.width(prefix)
            lower, _ = affordable(train, prefix, w)
            sites = train.sites(prefix, lower)
            choices = propose(train, i, prefix, sites)
            for mode, choice in zip(MODES, choices, strict=True):
                outputs[mode].compare(i, choice, survey)
            i += 1
    print("cuts", i)
    for f in outputs.values():
        f.report()


if __name__ == "__main__":
    replay()
