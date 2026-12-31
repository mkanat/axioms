"""Replay the pilot decisions at every cut without giving the live reader the recordings."""

from __future__ import annotations

import struct
from typing import TYPE_CHECKING

from ai.training.prose.history.extras import ELECTED, LABELS
from ai.training.prose.live.engine import Literal, Reader, short
from ai.training.prose.prepare import DATA
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Names, Words

PILOT = home(pilot=True)
WORK = PILOT / "prose"
OPENING = DATA / "opening" / "pilot"
HISTORY = DATA / "history" / "pilot"
JOINT = DATA / "joint" / "pilot"
FILES = {
    "combined": WORK / "combined" / "dev.six",
    "combined_col": WORK / "combined" / "dev.next",
    "rare": JOINT / "dev.rare_six",
    "gap": JOINT / "dev.gap_six",
    "joint": JOINT / "dev.six",
    "rare_col": JOINT / "dev.rare_next",
    "gap_col": JOINT / "dev.gap_next",
    "joint_col": JOINT / "dev.next",
    "confirmed": WORK / "returns" / "support" / "dev.whole.replies",
    "confirmed_col": WORK / "returns" / "support" / "dev.column.replies",
    "shorter": DATA / "returns" / "shorter" / "pilot" / "dev.replies",
    "fixed": WORK / "returns" / "fixed" / "dev.whole.replies",
    "fixed_col": WORK / "returns" / "fixed" / "dev.column.replies",
    "agreement": WORK / "partners" / "dev.agreement",
    "unseen": WORK / "partners" / "dev.unseen",
    "history": HISTORY / "dev.sixchange",
    "history_col": HISTORY / "dev.change",
    **{k: HISTORY / ("dev." + k) for k in LABELS},
    ELECTED: HISTORY / ("dev." + ELECTED),
    "return": WORK / "returns" / "dev.primary",
    "return_col": WORK / "returns" / "dev.columns",
    "supported": WORK / "returns" / "dev.three.all.marked",
    "supported_col": WORK / "returns" / "dev.three.all_columns.marked",
    "partners": WORK / "partners" / "dev.replies",
    "opening": OPENING / "dev.primary",
    "opening_col": OPENING / "dev.column",
}


def read(path: Path) -> memoryview[int]:
    """Read the small original ID tables."""
    return memoryview(path.read_bytes()).cast("I")


def numbering(names: Names) -> Callable[[int], int]:
    """Check all known IDs and deliberately assign unseen spellings in reverse order."""
    for i, w in enumerate(
        (PILOT / "links" / "index" / "words").read_text(encoding="utf-8").splitlines()
    ):
        if w != names.spelling(i) or (i and names.number(w) != i):
            raise ValueError(f"Spelling {i}")
    new = (WORK / "dev" / "new").read_text(encoding="utf-8").splitlines()
    for word in reversed(new):
        names.number(word)
    fresh = [names.number(w) for w in new]

    def remap(w: int) -> int:
        return w if w < names.known else fresh[w - names.known]

    return remap


class Recorded:
    """Read the pilot ledgers in the audit process."""

    def __init__(self, reader: Reader) -> None:
        """Adopt the live vocabulary even where its numbering has been permuted."""
        self.reader = reader
        self.remap = numbering(reader.names)
        self.old = {k: read(WORK / "literal" / f"dev.{k}") for k in ("one", "three")}
        self.ledgers = {
            k: {
                i: short(tuple(map(self.remap, block)))
                for i, *block in struct.iter_unpack("<7I", f.read_bytes())
            }
            for k, f in FILES.items()
        }
        self.checked = dict.fromkeys(FILES, 0)
        self.passages: set[int] = set()

    def check(self, n: int, seen: Evidence, earlier: tuple[Words, ...]) -> None:
        """Compare both full rows and check the reply with and without switches."""
        for k, truth in self.old.items():
            expected = Literal(*truth[8 * n : 8 * n + 8])
            got = seen.one if k == "one" else seen.three
            if (
                got != expected
                or seen.origins[k] != expected.whole
                or seen.origins[k + "_col"] != expected.column
            ):
                raise ValueError((n, k, got, expected))
        for rule, changes in self.ledgers.items():
            answer = self.reader.decide(seen, rule, earlier)
            column = rule.endswith("_col") or rule in {
                "partners",
                "agreement",
                "unseen",
                *LABELS,
                ELECTED,
            }
            origin = seen.one.column if column else seen.one.whole
            if n in changes:
                self.checked[rule] += 1
                target = changes[n]
            elif rule == ELECTED and n in self.ledgers["J-full"]:
                target = self.ledgers["J-full"][n]
            elif origin:
                target = short(tuple(self.reader.text[origin + 1 : origin + 7]))
            else:
                target = ()
            if answer.reply != target:
                raise ValueError((n, rule, answer, target))
            if answer.origin and answer.origin not in self.passages:
                self.reader.sources.locate(answer.origin)
                self.passages.add(answer.origin)


def replay() -> None:
    """Reassign unknown IDs and independently enumerate all positions in the pilot."""
    source = WORK / "dev"
    words = read(source / "text")
    starts = read(source / "starts")
    pages = read(source / "pages")
    earlier: tuple[Words, ...] = ()
    with Reader(pilot=True) as reader:
        prior = Recorded(reader)
        n = unknown = 0
        for r in range(len(starts) - 1):
            if not r or pages[r] != pages[r - 1]:
                earlier = ()
            row: Words = tuple(map(prior.remap, words[starts[r] : starts[r + 1] - 1]))
            for cut in range(1, len(row) + 1):
                prior.check(n, reader.inspect(row[:cut]), earlier)
                unknown += row[cut - 1] >= reader.names.known
                n += 1
            earlier = (*earlier, row)
        if any(len(v) != 8 * n for v in prior.old.values()) or any(
            len(prior.ledgers[k]) != prior.checked[k] for k in FILES
        ):
            raise ValueError("Wrong number of decisions")
        print(
            f"{n} cuts, {unknown} after an unseen spelling, {len(prior.passages)} donor addresses"
        )
        for rule, count in prior.checked.items():
            print(rule, count, "issued")


if __name__ == "__main__":
    replay()
