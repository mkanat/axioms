"""Count outputs after freezing them, keeping all article dependence visible."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.admit import ready
from ai.training.parallel.articles.answers import Screening, authors
from ai.training.parallel.articles.blind import rich
from ai.training.parallel.articles.endings import complete
from ai.training.parallel.articles.forecast import folded, forecasts
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.origins import END, LIMIT, OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.answers import Author
    from ai.training.parallel.articles.forecast import Answers, Forecast
    from ai.training.parallel.articles.history.run import Panel


PAIRS = (
    ("reuse", "copy"),
    ("projected", "reuse"),
    ("projected", "unmoved"),
    ("projected", "reverse"),
    ("single", "reuse"),
    ("agreement", "single"),
    ("agreement", "literal"),
    ("agreement", "transfer"),
    ("agreement", "count"),
    ("agreement", "whole12"),
    ("agreement", "greedy12"),
    ("whole12", "whole3"),
    ("greedy12", "greedy3"),
    ("whole12", "greedy12"),
    ("origin_two", "reuse"),
    ("frequent", "agreement"),
    ("majority", "agreement"),
    ("mutual", "agreement"),
    ("two", "agreement"),
    ("sole", "agreement"),
    ("attested", "agreement"),
    ("once", "agreement"),
    ("length", "agreement"),
    ("confirmed", "agreement"),
    ("together", "agreement"),
    ("together", "confirmed"),
    ("together", "whole12"),
)
LONG_PAIRS = (
    ("origin_moved", "origin_copy"),
    ("best_moved", "best_copy"),
    ("vote_moved", "best_moved"),
    ("vote_both", "vote_copy"),
    ("vote_both", "best_moved"),
    ("vote_both", "vote_moved"),
)


class Unit(NamedTuple):
    """All responses come from stored forecasts. The answer is used only here."""

    record: Author
    panel: Panel
    forecast: Forecast
    short: Answers
    whole: Answers
    width: int

    def retained(self, screen: Screening) -> bool:
        """Require every matching earlier paragraph and the current one to pass."""
        ids = (self.panel.row, *self.panel.sources)
        return screen.overlap.isdisjoint(ids)

    def sections(self, screen: Screening, *, first: bool) -> Iterator[str]:
        """Define strata of actual prompts and outcomes, never construction rules."""
        q = self.record.prompt
        yield "all"
        if screen.overlap.isdisjoint((q.row, q.previous)):
            yield "original_clear"
        if not self.retained(screen):
            return
        yield "screened"
        if first:
            yield "first"
        if not screen.embedded(self.record, (self.panel.row, *self.panel.sources)):
            yield "strict"
        yield from self.structure()
        yield from self.coverage(screen)

    def structure(self) -> Iterator[str]:
        """Group by visible prompt properties or actual decision changes."""
        start = self.record.prompt.start
        if rich(start):
            yield "lower5"
        if sum(w.isalpha() and w.islower() for w in start) >= 12 and 3 * sum(
            w.isalpha() for w in start
        ) >= 2 * len(start):
            yield "lower12"
        if len(self.panel.sources) > 1:
            yield "many"
        if self.forecast.contributors >= 2:
            yield "two_origins"
        if self.forecast.selected_contributors >= 2:
            yield "selected_two_origins"
        for name, control in (
            ("projected", "reuse"),
            ("agreement", "single"),
            ("two", "agreement"),
            ("attested", "agreement"),
            ("confirmed", "agreement"),
        ):
            if name in self.short and self.short[name] != self.short[control]:
                yield "changed_" + name
        if self.short["two"] != self.short["agreement"]:
            raw = set(lexical(self.short["two"])) - set(
                lexical(self.short["agreement"])
            )
            for text in self.record.prior():
                raw.difference_update(text.split())
            if raw:
                yield "outside"
        if self.width >= 0:
            yield "longer" if self.width > self.forecast.suffix else "shorter_or_equal"

    def coverage(self, screen: Screening) -> Iterator[str]:
        """Separate lexical novelty of the payload and of the join."""
        target = self.record.response()
        words = lexical(target)
        if len(words) >= 2:
            yield "two_words"
        novel, joined = screen.novelty(self.record)
        if novel:
            yield "novel"
            if END not in target:
                yield "novel6"
            if len(words) >= 4:
                yield "novel4"
            if self.forecast.contributors >= 2:
                yield "novel_two_origins"
            if self.forecast.selected_contributors >= 2:
                yield "novel_selected_origins"
        if joined:
            yield "new_join"
        long = len(self.record.whole()) >= 13
        if screen.fresh(self.record):
            yield "new_whole"
            if long:
                yield "long_new"
        if long:
            yield "long"
        if END not in target:
            yield "six_text"
        if END in target:
            yield "early_end"


def outcomes(
    split: str, *, local: bool = False
) -> Iterator[tuple[Panel, Forecast, Answers, int]]:
    """Allow a development-only comparison without waiting for literal controls."""
    if local:
        if split != "dev":
            raise ValueError("Use every control for the test")
        for p, f in zip(panels(split), forecasts(split), strict=True):
            yield p, f, f.answers, -1
    else:
        for trial, results in ready(split):
            yield trial.panel, trial.forecast, results, trial.literal.width


def units(split: str, *, local: bool = False) -> Iterator[Unit]:
    """Reject any mismatch in opening order across all proposal and answer files."""
    cases = outcomes(split, local=local)
    for rec, (p, f, short, width), (key, whole) in zip(
        authors(split), cases, complete(split), strict=True
    ):
        if rec.prompt.key() != key or key != (p.row, p.cut) or key != (f.row, f.cut):
            raise ValueError("Mismatched opening")
        yield Unit(
            rec,
            p,
            f,
            {k: folded(y) for k, y in short.items()},
            {k: folded(y) for k, y in whole.items()},
            width,
        )


@dataclass
class Pair:
    """Keep every win and loss on its originating page."""

    changed: int = 0
    wins: int = 0
    losses: int = 0
    net: Counter[str] = field(default_factory=Counter)

    def record(self, name: str, ref: Row, left: Row, right: Row) -> None:
        """Credit exact agreement only. Different wrong endings still count as changes."""
        if left != right:
            self.changed += 1
            self.wins += left == ref
            self.losses += right == ref
            self.net[name] += (left == ref) - (right == ref)

    def summary(self, pages: Counter[str]) -> dict[str, int | float]:
        """Reweight pages equally and delete the largest sources of influence."""
        net = self.wins - self.losses
        return {
            "different": self.changed,
            "wins": self.wins,
            "losses": self.losses,
            "net": net,
            "winning_pages": sum(v > 0 for v in self.net.values()),
            "losing_pages": sum(v < 0 for v in self.net.values()),
            "minus_ten": net - sum(self.net[p] for p, _ in pages.most_common(10)),
            "minus_best": net - max(0, max(self.net.values(), default=0)),
            "mean_change": sum(v / pages[p] for p, v in self.net.items()) / len(pages),
        }


@dataclass
class Scores:
    """Collect exact matches at fixed widths and over whole remainders."""

    pages: Counter[str] = field(default_factory=Counter)
    rows: set[int] = field(default_factory=set)
    counts: dict[str, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    pairs: dict[str, Pair] = field(default_factory=lambda: defaultdict(Pair))

    def update(self, unit: Unit) -> None:
        """Keep End as an ordinary signed position in the fixed-width tests."""
        q = unit.record.prompt
        self.pages[q.page] += 1
        self.rows.add(q.row)
        full = folded(unit.record.whole())
        ref = full[:LIMIT]
        self.compare(q.page, ref, unit.short, "exact")
        self.compare(q.page, full, unit.whole, "complete")
        for n in (1, 3, LIMIT):
            if len(ref) >= n:
                self.compare(
                    q.page, ref[:n], {k: v[:n] for k, v in unit.short.items()}, f"at{n}"
                )
        if len(lexical(ref)) >= 2:
            self.compare(
                q.page,
                lexical(ref),
                {k: lexical(v) for k, v in unit.short.items()},
                "lexical",
            )

    def compare(self, page: str, ref: Row, answers: Answers, label: str) -> None:
        """Retain separate denominators for each target length."""
        pieces = self.counts[label]
        pieces["requests"] += 1
        for name, value in answers.items():
            pieces[name] += ref == value
        if label in {"exact", "at6", "complete"}:
            for left, right in LONG_PAIRS if label == "complete" else PAIRS:
                if left in answers and right in answers:
                    self.pairs[f"{label} {left} {right}"].record(
                        page, ref, answers[left], answers[right]
                    )

    def summary(self) -> dict[str, object]:
        """Preserve the article and paragraph denominators as well as openings."""
        return {
            "pages": len(self.pages),
            "rows": len(self.rows),
            "largest": self.pages.most_common(1),
            "hits": self.counts,
            "pairs": {k: v.summary(self.pages) for k, v in self.pairs.items()},
        }


def score(split: str, *, local: bool = False) -> None:
    """Emit a complete report including each adverse comparison."""
    screen = Screening.read(split)
    totals: dict[str, Scores] = defaultdict(Scores)
    visited: set[int] = set()
    for unit in units(split, local=local):
        row = unit.panel.row
        for section in unit.sections(screen, first=row not in visited):
            totals[section].update(unit)
        visited.add(row)
    results = {k: v.summary() for k, v in totals.items()}
    name = "preliminary" if local else "report"
    (OUT / f"{split}.{name}.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    for section, values in totals.items():
        h = values.counts["exact"]
        print(
            section,
            h["requests"],
            len(values.rows),
            len(values.pages),
            h["agreement"],
            h["two"],
            h["together"],
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--local", action="store_true")
    args = cli.parse_args()
    score(args.split, local=args.local)
