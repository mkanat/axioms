"""Issue the optional comparison with independently observed paragraph exchanges."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.revisions.continuation.graph import LINKS, best, inputs
from ai.training.revisions.continuation.prepare import ROOT
from ai.training.revisions.continuation.tables import Names, Written
from ai.training.revisions.meaning.evidence import Arc, Pathway
from ai.training.revisions.meaning.lookup import Lookup

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.continuation.graph import Prompt


def nominate(q: Prompt, words: Names, table: Lookup) -> tuple[int, int, int]:
    """Use support only from the other training archive on the same page split."""
    direct = [0] * 3
    indirect = [0] * 3
    forward = [0] * 3
    y = words.show(q.interval)
    for d in (1, 2, 3):
        if not q.allowed(d):
            continue
        relation = table.get(words.show(q.original(d)), y)
        if isinstance(relation, Arc):
            direct[d - 1] = relation.pages
        elif isinstance(relation, Pathway):
            indirect[d - 1] = relation.count
            forward[d - 1] = relation.chain
    return best(direct, q.gap), best(indirect, q.gap), best(forward, q.gap)


def questions(folder: Path) -> None:
    """Keep the chosen positions, without any current continuation or labels."""
    ledger = Written(folder)
    words = Names(folder)
    table = Lookup()
    with (folder / "written" / "other_pairs").open("wb") as stream:
        for q in inputs(folder, ledger):
            stream.write(LINKS.pack(q.n, *nominate(q, words, table)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    questions(ROOT / parser.parse_args().split)
