"""Display the observed positions behind a selected interior exchange."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.recurrence.interior.returns.report import donor_prefix, pairs, selected
from ai.training.recurrence.interior.returns.witnesses import HERE
from ai.training.recurrence.ledger import DATA, SOURCE
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from ai.training.recurrence.interior.returns.witnesses import Choice
    from ai.training.recurrence.interior.returns.write import Ballot
    from ai.training.recurrence.ledger import Seq


def changed(split: str) -> dict[tuple[int, int], str]:
    """Return gains and losses in original order."""
    out = {}
    with (HERE / f"{split}.changes").open(encoding="utf-8") as f:
        for line in f:
            sign, row, cut, *_ = line.split()
            out[(int(row), int(cut))] = sign
    return out


class Display:
    """Read the visible and training spellings after the decisions are checked."""

    def __init__(self, split: str) -> None:
        """Recover training and newly encountered Masses."""
        self.s = Sites()
        self.train = Articles("train")
        self.source = Articles(split)
        self.labels = (
            (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
        )
        self.labels.extend(
            (DATA / f"{split}.new").read_text(encoding="utf-8").splitlines()
        )

    def text(self, x: Seq) -> str:
        """Make the terminal symbol explicit."""
        return " ".join(self.labels[t] if t else "End" for t in x)

    def interval(
        self, label: str, x: Seq, a: int, z: int, copy: tuple[int, int]
    ) -> None:
        """Mark the removed ends and the proposed exchanged Collection."""
        i, n = copy
        j = x[a:-z]
        print(
            label,
            self.text(x[:a]),
            "[",
            self.text(j[:i]),
            "{",
            self.text(j[i : i + n]),
            "}",
            self.text(j[i + n :]),
            "]",
            self.text(x[-z:]),
        )

    def show(self, p: Choice, b: Ballot, sign: str) -> None:
        """List earlier and later returns and the controls using other positions."""
        q = p.q
        t = selected(p, b)
        source = self.source.at(q.row).page
        donor = self.train.at(self.s.raw[4 * p.site]).page
        y = donor_prefix(self.s, p)
        print(sign, q.row, q.cut, "site", p.site, "pages", source, donor)
        print(
            "X",
            q.width,
            "B",
            q.b,
            "C",
            q.c,
            "W",
            q.literal,
            "L",
            q.matched,
            "a",
            p.a,
            "z",
            p.z,
        )
        self.interval("visible", q.visible, q.width + p.a, p.z, (t.i, t.u))
        self.interval("training", y, len(y) - len(p.y) - p.z, p.z, (t.j, t.v))
        print(t)
        for k in ("tie", "return", "shift", "rotate", "reflect"):
            print(k, self.text(b.output[k]))
        print()


def trace(split: str, position: list[int]) -> None:
    """Inspect one selected position or every exact change."""
    table = {(position[0], position[1]): "?"} if position else changed(split)
    reader = Display(split)
    for p, b in pairs(split, reader.s):
        key = p.q.row, p.q.cut
        if key in table:
            reader.show(p, b, table.pop(key))
            if not table:
                return
    if table:
        raise ValueError("Missing position")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("position", nargs="*", type=int)
    args = parser.parse_args()
    if len(args.position) not in {0, 2}:
        parser.error("Provide a row and a cut, or neither")
    trace(args.split, args.position)
