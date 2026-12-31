"""Post hoc omission check on the parent's independent masked readings."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.novel import locations
from ai.training.initials.realign.marks.interior import Panels
from ai.training.initials.realign.panel import FLAGS, reviewed
from ai.training.initials.realign.paths import paths
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from ai.training.initials.novel import Location
    from ai.training.initials.realign.paths import Paths
    from ai.training.initials.scan import Example


def agreement(a: str, b: str) -> str:
    """Require definite agreement and a final contribution from position nine."""
    if a != b or a in FLAGS or not a.endswith("9"):
        return ""
    return "".join("1" if str(i) in a else "0" for i in range(int(a[0]), 10))


def contested(
    checks: Panels, e: Example, where: Location, mask: str, options: Paths
) -> None:
    """Inspect a word only if some other legal path spans it with the opposite bit."""
    for distance in range(2, len(mask)):
        bit = mask[-distance]
        w = e.prior[-distance]
        if sign(w) == "." or not any(
            len(other) >= distance and other[-distance] != bit for other in options
        ):
            continue
        answers = {k: w in skip for k, skip in checks.skip.items()}
        answers["lower"] = sign(w) == "l"
        checks.panels["contested"].add(where, w, bit, answers)


def run() -> None:
    """Report all exclusions from the fixed sample, then score its interior words."""
    votes = reviewed()
    checks = Panels()
    sizes: Counter[str] = Counter()
    for e, loc in zip(examples("test"), locations("test"), strict=True):
        index = (e.row, e.column)
        if index != (loc.row, loc.col):
            raise ValueError("Different opening")
        if index not in votes:
            continue
        a, b = votes.pop(index)
        sizes["all"] += 1
        mask = agreement(a.letters, b.letters)
        if not mask:
            if a.letters == b.letters and a.letters not in FLAGS:
                sizes["other ending"] += 1
            else:
                sizes["no definite agreement"] += 1
            continue
        options = paths(e.prior, e.answer())
        if mask not in options:
            sizes["nonprojectable"] += 1
            continue
        sizes["eligible"] += 1
        checks.check(loc, e.prior, e.answer(), mask)
        contested(checks, e, loc, mask, options)
    if votes:
        raise ValueError("Unmatched judgments")
    for k, v in sorted(sizes.items()):
        print(k, v)
    checks.report()


if __name__ == "__main__":
    run()
