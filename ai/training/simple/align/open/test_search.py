# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Compare every condition with a full Cartesian enumeration on small piles."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.simple.align import ledger, prepare
from ai.training.simple.align.ledger import METHODS, MISSING
from ai.training.simple.align.open import cache, report, search, support

if TYPE_CHECKING:
    from ai.training.simple.align.open.support import Tokens, Weights


def fixture(folder: Path) -> list[str]:
    """Include tied originals, a missing opening, exclusions and a wide rarity."""
    pages = [str(i).encode() for i in range(1, 900) if not cache.held(str(i).encode())]
    training = [
        "Amber dawn amber dawn",
        "First B C D sea hill lake",
        *(["frequent"] * 65),
    ]
    questions = [
        "B C D E sea lake hill",
        "Amber top amber top",
        "Test",
        "",
        "Übel 1310 ( δ ) älter Straße straße",
        "Only This Is New * new false start the end",
        "same same same same clue clue clue",
        " ",
    ]
    for cohort in (folder, folder / "different"):
        cohort.mkdir(exist_ok=True)
        for lang in ("simple", "en"):
            first = training if cohort == folder else ["different"]
            second = questions.copy() if cohort == folder else ["two unlike topics"]
            if lang == "en" and cohort == folder:
                second[0] = "A B C E hill lake sea"
                second[3] = "Only English"
            for part, rows in (("train", first), ("dev", second)):
                (cohort / f"{part}.{lang}.txt").write_text(
                    "".join(f"{r}\n" for r in rows), encoding="utf-8"
                )
        roster = pages[: len(training)] if cohort == folder else [pages[len(training)]]
        (cohort / "train.meta").write_bytes(
            b"".join(i + b"\tignored\n" for i in roster)
        )
    extra = [
        "Here C D E sea hill lake",
        "stray Unknown Test",
        "Amber amber dawn",
        "Elsewhere 1310 ( Δ ) älter Straße strasse",
        "Other A B C clue clue clue clue",
        *(["Test"] * 300),
        *(["unrelated"] * 180),
    ]
    n = len(training) + 1
    (folder / "train.ids").write_bytes(b"\n".join(pages[: n + len(extra)]) + b"\n")
    (folder / "train.txt").write_bytes(
        b"\xff\n" * n + ("\n".join(extra) + "\n").encode()
    )
    return extra


def strengths(s: list[Tokens], e: list[Tokens], first: int) -> Weights:
    """Independently count supporting rows on each side, including repetitions."""
    full = [support.origins(t) for t in e]
    partial = [o for i, o in enumerate(full) if i >= first or i % 2 == 0]
    english = [
        Counter(x for row in pile for x in row)
        for pile in (full[:first], full, full, partial)
    ]
    simple = Counter(x for row in s for x in support.origins(row))
    limits = (64, 64, 64 * len(e) // len(s), 64 * len(partial) // len(s))
    return {
        x: tuple(
            65 + cap - n - tally[x] if 1 <= tally[x] <= cap else 0
            for cap, tally in zip(limits, english, strict=True)
        )
        for x, n in simple.items()
        if n <= 64
    }


class Open(unittest.TestCase):
    """The small corpus is exhausted in both directions for confirmation."""

    data: ClassVar[Path]
    path: ClassVar[Path]
    out: ClassVar[Path]
    study: ClassVar[Path]
    extras: ClassVar[list[str]]
    active: ClassVar[list[int]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Generate predictions while the two answer files are unavailable."""
        folder = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.data = folder
        cls.extras = fixture(folder)
        work = folder / "paired"
        cls.path = prepare.prepare("dev", folder, work)
        cls.study = work / "open"
        cache.build(folder, folder, cls.study)
        for lang in prepare.LANGS:
            (cls.path / "key" / lang).rename(folder / lang)
        prepare.write(cls.path, prepare.compile_program("match", work))
        search.predict("dev", search.compile_search(cls.study), work, folder, cls.study)
        for lang in prepare.LANGS:
            (folder / lang).rename(cls.path / "key" / lang)
        cls.out = cls.study / "dev" / "out"
        search.verify(cls.out)
        ledger.export("dev", work)
        report.run("dev", folder, work, cls.study)
        cls.active = list(memoryview((cls.out / "queries").read_bytes()).cast("I"))

    def piles(self, projection: str) -> tuple[list[Tokens], list[Tokens]]:
        """Add extra spellings to the original dictionary for a separate check."""
        first = search.counts(self.study / "cache")["excluded_paired"]
        indices = list(range(first + len(self.active)))
        simple = support.selected(self.path, "simple", indices)
        english = support.selected(self.path, "en", indices)
        with (self.path / "key" / "words").open(encoding="utf-8") as f:
            alphabet = {t.removesuffix("\n"): j for j, t in enumerate(f, 1)}
        english.extend(
            tuple(prepare.row(t.encode(), alphabet)[1:]) for t in self.extras
        )
        if projection == "hidden":
            return [support.spelling(t, hidden=True) for t in simple], [
                support.spelling(t, hidden=True) for t in english
            ]
        return simple, english

    def test_paired(self) -> None:
        """Compare every direct field including reverse confirmations."""
        for mask in search.PROJECTIONS:
            results = support.load(self.out, f"{mask}.paired", len(self.active))
            a, b = [
                memoryview((self.path / "out" / f"{mask}.{lang}").read_bytes()).cast(
                    "I"
                )
                for lang in ("simple", "en")
            ]
            for j, votes in zip(self.active, results, strict=True):
                support.direct(votes, j, a, b)

    def test_weights(self) -> None:
        """Document counts use presence, even if a spelling appears five times."""
        for mask in search.PROJECTIONS:
            s, e = self.piles(mask)
            w = strengths(s, e, len(s))
            needed = {x for j in self.active for x in support.origins(s[j])}
            recorded = support.read_weights(self.out / f"{mask}.origins")
            self.assertEqual(
                recorded, {x: y for x, y in w.items() if any(y) and x in needed}
            )
            self.assertGreater(max(x[2] for x in w.values()), 255)

    def check_choices(
        self, result: support.Ballots, scores: dict[int, tuple[int, ...]]
    ) -> None:
        """No candidate omitted, no ties dropped, and a true maximizer chosen."""
        self.assertEqual(result.links, sum(bool(v[0]) for v in scores.values()))
        for k, method in enumerate(METHODS):
            best = max(v[k] for v in scores.values())
            tied = {i for i, v in scores.items() if v[k] and v[k] == best}
            vote = result.votes[k]
            self.assertEqual((vote.rank, vote.ties), (best, len(tied)), method)
            self.assertIn(vote.row, tied or {MISSING})

    def test_cartesian(self) -> None:
        """Evaluate every possible English row even if no proposal is possible."""
        for mask in search.PROJECTIONS:
            s, e = self.piles(mask)
            w = strengths(s, e, len(s))
            for condition, rule in support.RULES.items():
                ballots = support.load(
                    self.out, f"{mask}.{condition}", len(self.active)
                )
                limit = (
                    len(s)
                    if condition in {"paired", "fixed_base", "scaled_base"}
                    else len(e)
                )
                for j, result in zip(self.active, ballots, strict=True):
                    scores = {
                        i: support.target(a, s[j], w)[rule]
                        for i, a in enumerate(e[:limit])
                        if condition != "dropout" or i >= len(s) or i % 2 == 0
                    }
                    self.check_choices(result, scores)
                    leader = result.votes[0]
                    confirmed = leader.ties == 1 and all(
                        support.target(e[leader.row], b, w)[rule][0] < leader.rank
                        for k, b in enumerate(s)
                        if k != j
                    )
                    self.assertEqual(confirmed, result.mutual)

    def test_fair_ties(self) -> None:
        """Unpaired rows can beat the independently shuffled originals at a tie."""
        ballots = support.load(self.out, "visible.scaled", len(self.active))
        result = next(row.votes[0] for row in ballots if row.votes[0].ties > 250)
        self.assertGreaterEqual(result.row, len(self.piles("visible")[0]))

    def test_seal(self) -> None:
        """Any altered prediction invalidates the entire scoring pass."""
        with TemporaryDirectory() as d:
            out = Path(d)
            for p in self.out.iterdir():
                (out / p.name).write_bytes(p.read_bytes())
            (out / "visible.paired").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Changed decisions"):
                search.verify(out)
