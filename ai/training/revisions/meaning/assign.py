"""Assign changed occupants to two old ones with identical surrounding columns."""

from __future__ import annotations

import argparse
from itertools import product, starmap
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.check_matrix import occupied
from ai.training.revisions.meaning.evidence import Arc, Pathway
from ai.training.revisions.meaning.lookup import Lookup
from ai.training.revisions.meaning.requests import paths

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.meaning.check_matrix import Visits

type Scores = dict[str, int]
SAMPLE = Struct("<5I")


class Evidence:
    """Use every alternative even when it was previously missing from the changes."""

    def __init__(self, folder: Path) -> None:
        """Open training observations and independent ordinary-use samples."""
        self.lookup = Lookup(folder)
        self.spans = memoryview(mapped(folder / "ranges")).cast("I")
        self.sample = mapped(folder / "samples")

    def visits(self, i: int) -> Visits:
        """Get each surviving exterior on the sampled pages."""
        first = self.spans[2 * i] * SAMPLE.size
        stop = self.spans[2 * i + 2] * SAMPLE.size
        return {
            page: (a, b, c, d)
            for page, a, b, c, d in SAMPLE.iter_unpack(self.sample[first:stop])
        }

    def pair(self, x: str, y: str) -> Scores:
        """Count signed and unsigned evidence, preserving earlier and later order."""
        i, j = self.lookup.ids.get(x, 0), self.lookup.ids.get(y, 0)
        link = self.lookup.by_id(i, j)
        arc = link if isinstance(link, Arc) else None
        path = link if isinstance(link, Pathway) else None
        support = occupied(self.visits(i), self.visits(j))
        a, b = x.replace(" ", ""), y.replace(" ", "")
        return {
            "pages": arc.pages if arc else 0,
            "forward": arc.forward if arc else 0,
            "backward": arc.backward if arc else 0,
            "variety": min(arc.pages, arc.outer) if arc else 0,
            "weaker": min(arc.forward, arc.backward, arc.pages // 2) if arc else 0,
            "third": path.count if path else 0,
            "chain": path.chain if path else 0,
            "strongest": path.best if path else 0,
            "signed": support.signed,
            "neighbors": support.both,
            "plain": support.plain,
            "mirrored": support.reflected,
            "opposite": support.flipped,
            "frequency": self.spans[2 * j + 1],
            "length": -abs(len(a) - len(b)),
            "letters": sum(c == d for c, d in zip(a, b, strict=False))
            + sum(c == d for c, d in zip(reversed(a), reversed(b), strict=False)),
        }

    def answer(self, x: str, y: str, a: str, b: str) -> tuple[str, Scores]:
        """Contrast straight and crossed assignments over the same four terms."""
        terms = x, y, a, b
        if len(set(terms)) != 4:
            raise ValueError("Need four different spellings")
        u, v, w, z = starmap(self.pair, product((x, y), (a, b)))
        known = all(term in self.lookup.ids for term in terms)
        route = "unknown"
        if known:
            route = "direct" if any(t["pages"] for t in (u, v, w, z)) else "absent"
        votes = {label: u[label] + z[label] - v[label] - w[label] for label in u}
        if votes["frequency"]:
            raise ValueError("Marginal evidence changed under reassignment")
        votes["mass_first"] = votes["letters"] or votes["pages"]
        votes["mass_second"] = votes["pages"] or votes["letters"]
        votes["role_first"] = votes["signed"] or votes["pages"]
        votes["tie_signed"] = votes["pages"] or votes["signed"]
        votes["tie_third"] = votes["pages"] or votes["third"]
        for k in ("pages", "signed", "neighbors"):
            votes["minimum_" + k] = min(u[k], z[k]) - min(w[k], v[k])
        return route, votes


def run(source: Path, training: Path) -> None:
    """No key, term frequency imbalance or paragraph identity can reach the writer."""
    table = Evidence(training)
    first = True
    with (
        (source / "assignments").open(encoding="utf-8") as f,
        (source / "predictions").open("w", encoding="ascii") as out,
    ):
        for line in f:
            x, y, a, b = line.removesuffix("\n").split("\t")
            tag, votes = table.answer(x, y, a, b)
            if first:
                print("tag", *votes, file=out)
                first = False
            print(tag, *votes.values(), file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    run(*paths(parser.parse_args().split))
