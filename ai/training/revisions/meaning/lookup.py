"""Query observed exchanges and indirect proposals using only frozen training evidence."""

from __future__ import annotations

import argparse
from array import array
from bisect import bisect_left
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.evidence import NA, SIZES, Arc, Pathway
from ai.training.revisions.meaning.positions import DATA

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.meaning.evidence import Links


def show_change(data: bytes) -> None:
    """Print both page addresses and the exact occupants."""
    page, rev, old, new, at, now, _, _, a, b, l2, l1, r1, r2 = (
        data.decode().removesuffix("\n").split("\t")
    )
    print(
        f"  {l2} {l1} [{a}] → [{b}] {r1} {r2}".replace("\1", "<Start>").replace(
            "\2", "<End>"
        )
    )
    print(f"  2023 https://en.wikipedia.org/?curid={page} row {old} token {at}")
    print(
        f"  2026 https://en.wikipedia.org/w/index.php?oldid={rev} row {new} token {now}"
    )


class Pairs:
    """Address the sorted direct or indirect table."""

    def __init__(self, folder: Path, name: str) -> None:
        """Keep only two term numbers per row in the lookup table."""
        self.kind = Arc if name == "arcs" else Pathway
        self.size = SIZES[name]
        file = folder / name
        self.rows = mapped(file) if file.stat().st_size else b""
        self.keys = array(
            "Q",
            ((int(r[0]) << 32) + int(r[1]) for r in self.size.iter_unpack(self.rows)),
        )

    def find(self, x: int, y: int) -> Links | None:
        """Use smaller term ID first, then restore the requested direction."""
        key = (min(x, y) << 32) + max(x, y)
        i = bisect_left(self.keys, key)
        if i >= len(self.keys) or self.keys[i] != key:
            return None
        row = self.kind(*self.size.unpack_from(self.rows, i * self.size.size))
        if x < y:
            return row
        if isinstance(row, Arc):
            return row._replace(
                x=x,
                y=y,
                forward=row.backward,
                backward=row.forward,
                first=row.second,
                second=row.first,
            )
        return row._replace(x=x, y=y, chain=row.reverse, reverse=row.chain)


class Lookup:
    """Find X→Y counts given exact words or Collections, never external labels."""

    def __init__(self, folder: Path = DATA / "train") -> None:
        """Load the spelling table and key arrays beside the sample."""
        self.folder = folder
        self.names = (folder / "centers").read_text(encoding="utf-8").splitlines()
        self.ids = {s: i for i, s in enumerate(self.names)}
        self.direct = Pairs(folder, "arcs")
        self.indirect = Pairs(folder, "pathways")

    def get(self, x: str, y: str) -> Links | None:
        """Return Arc, Pathway, or no evidence. Fold case and preserve spaces."""
        return self.by_id(self.ids.get(x.casefold(), 0), self.ids.get(y.casefold(), 0))

    def by_id(self, x: int, y: int) -> Links | None:
        """Query numeric IDs from the same inventory."""
        if not x or not y or x == y:
            return None
        return self.direct.find(x, y) or self.indirect.find(x, y)

    def show(self, x: str, y: str) -> None:
        """Identify a witness in each observed direction or a third intermediary."""
        row = self.get(x, y)
        if row is None:
            print(x, y, "no evidence")
            return
        if isinstance(row, Pathway):
            z = self.names[row.via]
            print(x, "through", z, "to", y, row)
            self.show(x, z)
            self.show(z, y)
            return
        print(x, y, row)
        targets = {r for r in (row.first, row.second) if r != NA}
        with (self.folder / "windows").open("rb") as f:
            for n, data in enumerate(f):
                if n not in targets:
                    continue
                show_change(data)
                targets.remove(n)
                if not targets:
                    break
        if targets:
            raise ValueError("Missing witnesses")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("x")
    parser.add_argument("y")
    parser.add_argument(
        "--dev", action="store_true", help="use the small, in-sample rehearsal"
    )
    a = parser.parse_args()
    Lookup(DATA / ("dev" if a.dev else "train")).show(a.x, a.y)
