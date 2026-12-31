"""After scoring, check which unseen continuations any new rule supplied."""

from __future__ import annotations

from collections import Counter

from .run import openings
from .score import cases


def compare() -> str:
    """Print locations only, with the rule names and size of each intersection."""
    result = ["page\trow\trules"]
    count: Counter[str] = Counter()
    for p, x in zip(openings("test"), cases("test"), strict=True):
        if 0 in x.gold or not x.clean or not x.absent:
            continue
        count["eligible"] += 1
        hits = [name for name, reply in x.answers(6).items() if reply == x.gold]
        new = [name for name in hits if name in x.choices]
        count["earlier"] += "combined" in hits
        count["present"] += bool(new)
        count["both"] += bool(new) and "combined" in hits
        if new:
            result.append(f"{p.page}\t{p.row}\t{','.join(new)}")
    return "\n".join([*result, *(f"{k}\t{v}" for k, v in sorted(count.items()))])


if __name__ == "__main__":
    print(compare())
