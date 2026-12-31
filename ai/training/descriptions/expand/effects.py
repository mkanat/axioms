"""Score paired prose continuations after each writing stage has closed."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.descriptions.expand import cards, inputs, judge, ledger, project

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Words


class Screen(NamedTuple):
    """Mark repetitions in the separate all-paragraph text after writing."""

    overlaps: memoryview[int]
    same: memoryview[int]
    starts: memoryview[int]

    @classmethod
    def read(cls, part: str) -> Screen:
        """Use the same agreement checks as the shared prose experiment."""
        root = inputs.BASE.parent / "prose" / "overlap"
        return cls(
            memoryview(mapped(root / f"{part}.rows")).cast("I"),
            memoryview(mapped(root / f"{part}.six")).cast("I"),
            memoryview(mapped(root.parent / part / "starts")).cast("I"),
        )


def contains(words: Words, phrase: Words) -> bool:
    """Require exact words in one supplied row."""
    return any(
        words[i : i + len(phrase)] == phrase
        for i in range(len(words) - len(phrase) + 1)
    )


def repetitions(article: judge.Article, cut: int, screen: Screen) -> Iterator[str]:
    """Look for memorized rows, sixes, and portions already available in the prompt."""
    clear = not any(screen.overlaps[article.ordinal * 2 : article.ordinal * 2 + 2])
    if clear:
        yield "clear"
    truth = article.body[cut : cut + 6]
    if (
        cut
        and len(truth) == 6
        and not screen.same[screen.starts[article.ordinal] + cut - 3 - article.ordinal]
    ):
        yield "new_six"
        if not contains(article.d, truth) and not contains(article.body[:cut], truth):
            yield "new_unsupplied"


def supporters(sites: int, votes: int) -> str:
    """Separate solitary evidence from full-reply agreement among alternatives."""
    if not 1 <= votes <= sites:
        raise ValueError("Invalid exchange support")
    if sites == 1:
        return "one"
    if votes == 1:
        return "different"
    return "unanimous" if votes == sites else "some"


class Eligibility:
    """Distinguish questions the writer could resolve by moving words."""

    def __init__(self, part: str, known: int, *, pilot: bool) -> None:
        """Track the earliest page with a given description."""
        self.known = known
        self.first: set[Words] = set()
        self.screen = None if pilot else Screen.read(part)

    def groups(self, article: judge.Article, row: ledger.Decisions) -> list[str]:
        """Assign independent and nested comparisons for one opening."""
        out = ["all", "exact" if row.exact else "new_short"]
        if article.d not in self.first:
            out.append("first_per_short")
            self.first.add(article.d)
        if self.screen:
            out.extend(repetitions(article, row.k, self.screen))
        if article.body[: row.k] == article.name:
            out.append("name")
        if row.n_sites and not row.exact:
            out.append("other")
        if not row.exact or row.n_sites < 1000:
            out.append("below_thousand")
        if row.exact and row.n_sites >= 1000:
            out.append("thousand")
        r = row.proposals["reciprocal"]
        if r.response != row.proposals["aligned"].response:
            out.append("changed")
        if r.earlier:
            out.append("prior")
        if r.position != ledger.MISSING:
            group = "placed_" + supporters(r.sites, r.votes)
            out.extend(
                ("placed", group, group + ("_varied" if r.varied else "_no_other"))
            )
            if r.varied:
                out.append("varied")
            if r.inserted != r.removed:
                out.append("different_width")
            if any(self.known <= w < ledger.MISSING for w in r.response):
                out.append("unseen_mass")
        return out


def grades(
    article: judge.Article, row: ledger.Decisions, words: list[str]
) -> dict[str, judge.Graded]:
    """Compute per-question correctness once."""
    target = article.body[row.k :]
    return {
        name: judge.grade(x.answer(words, str(article.number), row.k), target)
        for name, x in row.proposals.items()
    }


def add(
    panels: judge.Panels, groups: list[str], slate: dict[str, judge.Graded]
) -> None:
    """Compare all writers broadly, then focus on the mechanism for changed cases."""
    for group in groups:
        if group in {
            "all",
            "exact",
            "new_short",
            "name",
            "clear",
            "first_per_short",
            "thousand",
            "below_thousand",
            "matched",
        }:
            for method in ledger.METHODS:
                other = "column" if method.endswith("_col") else "plain"
                panels.compare(group, method, other, slate)
        for a, b in (
            ("aligned", "description"),
            ("forward", "aligned"),
            ("reciprocal", "aligned"),
            ("reciprocal", "forward"),
            ("reciprocal", "fixed_reciprocal"),
            ("reciprocal_col", "aligned_col"),
            ("forward", "fixed_forward"),
            ("forward", "late"),
            ("confirmed", "aligned"),
        ):
            panels.compare(group, a, b, slate)


def swapped(
    panels: judge.Panels,
    slate: dict[str, judge.Graded],
    alternative: dict[str, judge.Graded],
    *,
    same: bool,
) -> None:
    """Evaluate the very same writers with another visible description."""
    for name, a in slate.items():
        panels.cells[("swapped", name, "other_description")].add(a, alternative[name])
        if same:
            panels.cells[("swapped_same_seen", name, "other_description")].add(
                a, alternative[name]
            )


def assess(
    part: str, cut: int, folder: Path, *, pilot: bool = False, early: bool = False
) -> None:
    """All baselines see precisely the same prefix on each of the cuts."""
    source = inputs.index(pilot=pilot)
    known = (source / "source" / "counts").stat().st_size // 4 - 1
    words = cards.vocabulary(source, folder)
    selection = Eligibility(part, known, pilot=pilot)
    counts = judge.Panels()
    extra = ledger.read(folder / "masked.ledger") if cut == 8 and not early else None
    other = ledger.read(folder / "swap.ledger")
    for row, article, has_swap, paired in project.rows(part, cut, folder, pilot=pilot):
        cross = next(other) if has_swap else None
        if cross is not None and (cross.n != row.n or cross.k != cut):
            raise ValueError("Unpaired swap")
        if article is None:
            continue
        slate = grades(article, row, words)
        add(counts, selection.groups(article, row), slate)
        if cross is not None and paired:
            swapped(
                counts,
                slate,
                grades(article, cross, words),
                same=cross.exact == row.exact,
            )
        if extra is not None:
            alt = next(extra)
            if alt.n != row.n or alt.k != cut or alt.exact:
                raise ValueError("Masked agreement retained the original")
            if row.exact:
                if alt.n_sites:
                    add(counts, ["matched"], grades(article, alt, words))
            elif alt != row:
                raise ValueError("Removing an absent description changed the result")
    if next(other, None) or (extra is not None and next(extra, None)):
        raise ValueError("Extra answers")
    counts.save(folder / ("preliminary.tsv" if early else "effects.tsv"))


def main() -> None:
    """Read all three fixed opening lengths separately."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("dev", "test"))
    p.add_argument("--cut", type=int, choices=inputs.CUTS)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--early", action="store_true")
    args = p.parse_args()
    if (args.pilot or args.early) and args.part != "dev":
        p.error("Use only dev")
    for k in [args.cut] if args.cut is not None else inputs.CUTS:
        print(args.part, k, flush=True)
        assess(
            args.part,
            k,
            inputs.work(pilot=args.pilot) / args.part / str(k),
            pilot=args.pilot,
            early=args.early,
        )


if __name__ == "__main__":
    main()
