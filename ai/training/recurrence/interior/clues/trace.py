"""Display an original contest and optionally change just one interior Mass."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.prose.literal.audit import binary
from ai.training.recurrence.interior.clues.elect import (
    contest,
    frequencies,
    openings,
    post,
    winners,
)
from ai.training.recurrence.interior.request import KINDS
from ai.training.recurrence.ledger import DATA, SOURCE
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from ai.training.recurrence.interior.origins import Election
    from ai.training.recurrence.ledger import Seq


class Reader:
    """Show a contest on the same observations before and after a visible edit."""

    def __init__(self, split: str) -> None:
        """Read only the training and split spelling tables and page IDs."""
        self.split = split
        self.labels = (
            (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
        )
        self.labels.extend(
            (DATA / f"{split}.new").read_text(encoding="utf-8").splitlines()
        )
        self.counts = frequencies(binary(SOURCE / "index" / "counts"))
        self.s = Sites()
        self.pages = Articles(split)
        self.training = Articles("train")

    def text(self, x: Seq) -> str:
        """Display position markers distinctly from literal words."""
        return " ".join(
            (self.labels[k] if k else "End") if k >= 0 else f"X[{-k - 1}]" for k in x
        )

    def show(self, e: Election) -> None:
        """Show support, source and prior positions for each leading offer."""
        t = contest(self.s, e)
        if not t.active:
            raise ValueError("The first contested position is not entirely literal")
        print(
            "Page",
            self.pages.at(e.q.row).page,
            "row",
            e.q.row,
            "visible",
            e.q.cut,
            "dispute",
            t.h,
        )
        print("Interior", self.text(t.inner))
        chosen = winners(t, self.counts)
        for r in t.rows:
            i = -r.match[-1]
            names = [
                k
                for k in ("tie", "cue", "rare", "column", "column_first", "top")
                if chosen[k] == r
            ]
            if len(t.rows) > 10 and not names:
                continue
            print(len(r.sites), "votes", self.text(r.answer), *names)
            print(
                "  site",
                i,
                "page",
                self.training.at(self.s.raw[4 * i]).page,
                "interior",
                self.text(r.inner),
            )

    def trace(
        self, kind: str, row: int, cut: int, edit: tuple[int, str] | None
    ) -> None:
        """Recompute rankings without changing the membership of the original tie."""
        stream = (
            openings(self.s, self.split)
            if kind == "prefix"
            else post(self.s, self.split, kind)
        )
        for e in stream:
            q = e.q
            if (q.row, q.cut) != (row, cut):
                continue
            self.show(e)
            if edit:
                index, name = edit
                if not q.width + int(e.votes["a"]) <= index < q.cut - int(e.votes["z"]):
                    raise ValueError("Edit outside the retained interval")
                changed = list(q.visible)
                changed[index] = self.labels.index(name.casefold())
                print("After changing", index, "to", name)
                self.show(e._replace(q=q._replace(visible=tuple(changed))))
            return
        raise ValueError("No retained tie at this opening")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("kind", choices=KINDS)
    parser.add_argument("row", type=int)
    parser.add_argument("cut", type=int)
    parser.add_argument("--change", nargs=2)
    args = parser.parse_args()
    change = (int(args.change[0]), args.change[1]) if args.change else None
    Reader(args.split).trace(args.kind, args.row, args.cut, change)
