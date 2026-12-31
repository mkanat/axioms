"""Match both published decision streams and all shared score columns independently."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.combined.checks.report import Row

CODES = bytes([1, *range(1, 256)])
METHODS = {"one": "one", "literal": "strong", "article": "history"}
INTERVENTIONS = {
    "confirmed": "confirmed",
    "article": "history",
    "opening": "opening",
    "interval": "rest",
    "joint": "joint",
    "column_tie": "both",
}
TESTS = {"1": "next", "2": "two", "3": "three", "6": "six", "_full": "through"}
STATS = {
    "base": "before",
    "trial": "after",
    "win": "gains",
    "lose": "losses",
    "up": "up",
    "down": "down",
    "without_ten": "without_ten",
}


def compare_routes(t: Trial, where: Path) -> int:
    """Collapse One and the selected literal to decision code 1."""
    n = 0
    with (
        (t.work / "routes").open("rb") as entries,
        (where / f"{t.split}.next.decisions").open("rb") as first,
        (where / f"{t.split}.six.decisions").open("rb") as whole,
    ):
        while chunk := entries.read(8 << 20):
            if len(chunk) % 8:
                raise ValueError("Partial route")
            for pos, f in ((2, first), (6, whole)):
                confirmed = chunk[pos::8].translate(CODES)
                if f.read(len(confirmed)) != confirmed:
                    raise ValueError(
                        f"Decision code difference in {f.name} from request {n}"
                    )
            n += len(chunk) // 8
        if first.read(1) or whole.read(1):
            raise ValueError("Additional official decision")
    return n


class Scores:
    """Compare the names in each combined table with the independently counted ones."""

    def __init__(self, t: Trial, ballot: str) -> None:
        """Use the published and independent aggregates only."""
        p = t.home / "prose" / "combined" / f"{t.split}.{ballot}.panels.tsv"
        self.count = 0
        self.original = {
            (r["comparison"], r["slice"]): r
            for r in rows(p)
            if r["trial"] == "combined"
        }
        self.ours = {
            (r["group"], r["comparison"]): r
            for r in rows(t.work / "scores.tsv")
            if r["trial"] == ballot
        }
        self.offers = {
            r["method"]: r for r in rows(t.work / "offers.tsv") if r["ballot"] == ballot
        }
        self.exposure = {
            (r["scope"], r["group"]): r
            for r in rows(t.work / "exposure.tsv")
            if r["trial"] == "six" and r["comparison"] == "strong"
        }
        self.ballot = ballot

    def require(self, published: Row, key: str, actual: int | str) -> None:
        """Check counts rather than rounded success rates."""
        if int(published[key]) != int(actual):
            raise ValueError(
                (
                    self.ballot,
                    published["comparison"],
                    published["slice"],
                    key,
                    published[key],
                    actual,
                )
            )
        self.count += 1

    def paired(self, row: Row, direct: Row, suffix: str) -> None:
        """Match the score, changes and paired signs at the stated horizon."""
        size = {"1": "n", "_full": "n"}.get(suffix, "n" + suffix)
        self.require(row, size, direct["n"])
        for heading, column in STATS.items():
            if heading + suffix in row:
                self.require(row, heading + suffix, direct[column])
        if suffix in {"1", "_full"}:
            self.require(row, "diff1" if suffix == "1" else "diff", direct["changed"])

    def ordinary(self) -> None:
        """Match the full denominators, refusals and outcomes of the three comparisons."""
        for key, method in METHODS.items():
            row = self.original[(key, "all")]
            self.require(row, "pages", self.ours[("next", method)]["pages"])
            self.require(row, "pass", self.offers["combined"]["passes"])
            self.require(row, "old_end", self.offers[method]["stops"])
            self.require(row, "end", self.offers["combined"]["stops"])
            self.require(row, "old_end_hit", self.ours[("terminal", method)]["before"])
            self.require(row, "end_hit", self.ours[("terminal", method)]["after"])
            for suffix, task in TESTS.items():
                self.paired(row, self.ours[(task, method)], suffix)
        self.paired(
            self.original[("literal", "immediate_end")],
            self.ours[("terminal", "strong")],
            "1",
        )
        self.paired(
            self.original[("literal", "ends_early")],
            self.ours[("short", "strong")],
            "_full",
        )

    def sixes(self) -> None:
        """Verify all shared article, source and eligibility subsets of real sixes."""
        for label in ("clear", "first_paragraph", "later_paragraph"):
            self.paired(
                self.original[("literal", label)], self.exposure[("text", label)], "6"
            )
        for public, own in INTERVENTIONS.items():
            key = ("literal", "via_" + public)
            if key in self.original and ("winner", own) in self.exposure:
                self.paired(self.original[key], self.exposure[("winner", own)], "6")
            elif ("winner", own) in self.exposure:
                raise ValueError("Unreported intervention")
        for subset, scope, choices in (
            ("novel", "source", ("absent", "E", "P", "EP")),
            ("via_literal", "winner", ("one", "strong")),
        ):
            for heading, column in (
                ("n6", "n"),
                ("base6", "before"),
                ("trial6", "after"),
                ("win6", "gains"),
                ("lose6", "losses"),
            ):
                total = sum(
                    int(self.exposure[(scope, k)][column])
                    for k in choices
                    if (scope, k) in self.exposure
                )
                self.require(self.original[("literal", subset)], heading, total)


def run(t: Trial) -> None:
    """Require the active rule and the primary score groups to agree."""
    n = compare_routes(t, t.home / "prose" / "combined")
    checked = 0
    for name in ("next", "six"):
        metrics = Scores(t, name)
        metrics.ordinary()
        if name == "six":
            metrics.sixes()
        checked += metrics.count
    message = f"{2 * n} source decisions and {checked} score counts match"
    print(message)
    (t.work / "consistency.log").write_text(message + "\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    a = parser.parse_args()
    run(Trial(a.split, a.pilot))
