"""Describe which minimum lengths of the earlier K screen were unavailable."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict

from ai.training.recurrence.ledger import records
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.open.score import Effect, candidates
from ai.training.recurrence.suffix.write import INDEX, OUT


def group(cut: int, width: int) -> str:
    """Require one X, two B positions and three C positions for K."""
    if cut < 6:
        return "short_opening"
    return "unsupported_C" if width < 3 else "other"


def run(split: str) -> None:
    """Use all openings outside K and deduplicate before checking reference length."""
    v = Vocab(INDEX)
    total: Counter[str] = Counter()
    stats: dict[str, Effect] = defaultdict(Effect)
    first: dict[str, Effect] = defaultdict(Effect)
    seen = set()
    for t, d in zip(
        candidates(split, v), records(OUT / f"{split}.all.tsv"), strict=True
    ):
        q = len(t.visible)
        if (int(d["row"]), int(d["cut"])) != (t.row, q):
            raise ValueError("Different literal opening")
        if t.old:
            continue
        name = group(q, int(d["width"]))
        total[name] += 0 not in t.truth
        if not t.own:
            continue
        m = t.own.marker
        key = (t.row, q + m.step, m.width)
        stats[name].add(t, m)
        if key not in seen:
            first[name].add(t, m)
            seen.add(key)
    print("group six switched wins losses first first_wins first_losses")
    for name in ("short_opening", "unsupported_C", "other"):
        a, b = stats[name], first[name]
        print(
            name,
            total[name],
            a.eligible,
            a.wins,
            a.losses,
            b.eligible,
            b.wins,
            b.losses,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
