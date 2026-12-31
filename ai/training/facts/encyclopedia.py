"""Replay both frozen panels on the introductory paragraphs of Wikipedia."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.facts.run import (
    CONTRAST,
    PROBES,
    TEMPLATE,
    Evidence,
    Relation,
    adjacent,
    cue_positions,
    evaluate,
    masses,
    winners,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.facts.run import Pair, Scores

SOURCE = Path("tmp/symbols/encyclopedia/train.txt")
WORK = Path("tmp/symbols/facts")
PANELS = (PROBES, PROBES.with_name("states.tsv"))


def segments(line: str) -> Iterator[str]:
    """End a component after an exact punctuation token, keeping the token."""
    words = line.split()
    start = 0
    for stop, word in enumerate(words, 1):
        if word in {".", "!", "?"}:
            yield " ".join(words[start:stop]) + "\n"
            start = stop
    if start < len(words):
        yield " ".join(words[start:]) + "\n"


def gaps(rows: Iterable[str], template: str, x: str) -> Counter[tuple[str, ...]]:
    """Report observed gaps before a traced X without changing the anchor."""
    anchor = template.partition("[]")[0].strip().casefold()
    width = len(anchor.split())
    counts: Counter[tuple[str, ...]] = Counter()
    for line in rows:
        if x not in line or anchor not in line.casefold():
            continue
        row = masses(line)
        for i, name in enumerate(row):
            if name != x:
                continue
            for j in range(i - width, max(-1, i - 9), -1):
                if " ".join(row[j : j + width]).casefold() == anchor:
                    counts[tuple(row[j + width : i])] += 1
                    break
    return counts


def endpoints(source: Path, subjects: set[str]) -> Counter[str]:
    """Allocate paragraph totals only for X or potential Y in either panel."""
    names: Counter[str] = Counter(dict.fromkeys(subjects, 0))
    first = {x.split()[0] for x in subjects}
    with source.open(encoding="utf-8") as rows:
        for line in rows:
            if first.isdisjoint(line.split()):
                continue
            present = {x for x in masses(line) if x[0].isupper()}
            if not subjects.isdisjoint(present):
                for x in present:
                    names.setdefault(x, 0)
    return names


@dataclass
class Projection:
    """Share global totals and roles while reading each X's witnesses separately."""

    source: Path
    folder: Path
    subjects: set[str]
    drop_titles: bool = False
    ends: bool = False
    data: Evidence = field(default_factory=Evidence, init=False)
    files: dict[str, Path] = field(init=False)

    def __post_init__(self) -> None:
        """Reserve count and file entries without consulting the answers."""
        self.data.totals = endpoints(self.source, self.subjects)
        self.files = {
            x: self.folder / str(i) for i, x in enumerate(sorted(self.subjects))
        }
        print("distinct endpoints", len(self.data.totals))

    def rows(self) -> Iterator[str]:
        """Use a whole lead by default, or split it at literal End positions."""
        if self.ends:
            for line in self.articles():
                yield from segments(line)
        else:
            yield from self.articles()

    def articles(self) -> Iterator[str]:
        """Optionally exclude every article titled with any possible endpoint."""
        with self.source.open(encoding="utf-8") as rows:
            if not self.drop_titles:
                yield from rows
                return
            skipped = 0
            with self.source.with_suffix(".titles").open(encoding="utf-8") as titles:
                for title, row in zip(titles, rows, strict=True):
                    if title.rstrip("\n") in self.data.totals:
                        skipped += 1
                    else:
                        yield row
            print("articles excluded", skipped)

    def discover(
        self,
        templates: list[str],
        panels: list[list[str]],
        *,
        trace: str | None = None,
    ) -> list[list[Relation]]:
        """Count all prompt Masses once. Only rows with a left anchor can align."""
        anchors = {t.casefold().partition("[]")[0].strip() for t in templates}
        words = {w for t in templates for w in t.casefold().replace("[]", " ").split()}
        totals: Counter[str] = Counter()
        matching: list[str] = []
        for line in self.rows():
            text = line.casefold()
            totals.update(w for w in text.split() if w in words)
            if any(anchor in text for anchor in anchors):
                matching.append(line)
        if trace:
            print(
                "gaps before", trace, gaps(matching, templates[0], trace).most_common(5)
            )
        return [
            [Relation.discover(matching, t, panel, totals=totals) for panel in panels]
            for t in templates
        ]

    def gather(self, relations: list[Relation]) -> None:
        """Collect shared counts and spool the non-cue paragraphs containing X."""
        cues = {r.cue for r in relations}
        seeds = {pair for r in relations for pair in r.seeds}
        origins = {x for x, _ in seeds}
        with ExitStack() as stack:
            streams = {
                x: stack.enter_context(path.open("w", encoding="utf-8"))
                for x, path in self.files.items()
            }
            for line in self.rows():
                if not cues.isdisjoint(line.casefold().split()):
                    self.data.collect([line], self.subjects, cues)
                    continue
                row = masses(line)
                present = {x for x in row if x[0].isupper()}
                self.data.totals.update(present & self.data.totals.keys())
                for x in self.subjects & present:
                    streams[x].write(line)
                if not origins.isdisjoint(present):
                    self._align(row, origins, seeds)
        for relation in relations:
            tails = Counter(y for _, y in relation.seeds)
            print(
                "most frequent aligned endpoints",
                sorted(tails.items(), key=lambda p: (-p[1], p[0]))[:5],
            )
            relation.transfer(self.data)

    def _align(self, row: list[str], origins: set[str], seeds: set[Pair]) -> None:
        for i, x in enumerate(row):
            if x in origins:
                for bridge, y in adjacent(row, i):
                    if (x, y) in seeds:
                        self.data.bridges[(x, y)].add(bridge)

    def predict(
        self,
        subjects: list[str],
        target: Relation,
        comparison: Relation | None,
        *,
        trace: str | None = None,
    ) -> Iterator[tuple[str, dict[str, Scores]]]:
        """Use the same scorer on every eligible candidate, one subject at a time."""
        for x in subjects:
            local = Evidence()
            with self.files[x].open(encoding="utf-8") as rows:
                local.collect(rows, {x}, set())
            local.totals = self.data.totals
            local.roles = self.data.roles
            result = target.predict(x, local, comparison)
            if trace == x:
                for y in winners(result["transfer"]):
                    describe(x, y, local, target)
            yield x, result


def describe(x: str, y: str, data: Evidence, target: Relation) -> None:
    """Print the transfer winner's row counts and strongest contributing intervals."""
    terms = [(target.weights[b], b) for b in data.bridges[(x, y)] if target.weights[b]]
    print(
        "transfer evidence",
        x,
        "→",
        y,
        "X rows",
        data.totals[x],
        "Y rows",
        data.totals[y],
        "shared",
        data.pairs[x][y],
        "W",
        sum(n for n, _ in terms),
        "from",
        len(terms),
        "intervals, strongest",
        sorted(terms, reverse=True)[:3],
    )


def support(
    articles: Iterable[str], answers: dict[str, str], cue: str
) -> tuple[set[str], set[str]]:
    """After scoring, check reference positions in X-free segments and articles."""
    names: dict[str, set[str]] = defaultdict(set)
    for x, y in answers.items():
        names[y].add(x)
    local: set[str] = set()
    separate: set[str] = set()
    for article in articles:
        if cue not in article.casefold():
            continue
        text = " " + " ".join(article.casefold().split()) + " "
        for unit in segments(article):
            clause = " " + " ".join(unit.casefold().split()) + " "
            if cue not in clause:
                continue
            for y, _ in cue_positions(masses(unit), cue):
                for x in names.get(y, ()):
                    raw = " " + x.casefold() + " "
                    if raw not in clause:
                        local.add(x)
                    if raw not in text:
                        separate.add(x)
    return local, separate


def audit(
    table: Projection, panels: list[dict[str, str]], hits: set[str], cue: str
) -> None:
    """Check reference spellings only after both panels have finished."""
    answers = {x: y for panel in panels for x, y in panel.items()}
    local, separate = support(table.articles(), answers, cue)
    titles_path = table.source.with_suffix(".titles")
    if titles_path.exists():
        labels = set(answers) | set(answers.values())
        with titles_path.open(encoding="utf-8") as titles:
            matched = labels.intersection(t.rstrip("\n") for t in titles)
        for panel in panels:
            print(
                "subjects",
                len(panel),
                "source title X",
                len(set(panel) & matched),
                "source title Y",
                len(set(panel.values()) & matched),
            )
    for panel in panels:
        subjects = set(panel)
        print(
            "subjects",
            len(panel),
            "X-free segment",
            len(subjects & local),
            "X-free article",
            len(subjects & separate),
        )
        correct = hits & subjects
        dependent = sorted((correct & local) - separate)
        print(
            "separate hits relying on another segment in the same article",
            len(dependent),
            "of",
            len(correct),
            dependent,
        )


def main() -> None:
    """Run both panels with optional article and relation controls."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, default=SOURCE, help="Prepared train.txt"
    )
    parser.add_argument(
        "--ends",
        nargs="?",
        const="both",
        choices=("both", "discovery", "transfer"),
        help="Split at . ! ? in both passes or just the named one.",
    )
    parser.add_argument(
        "--contrast", action="store_true", help="Also use the largest-city prompt."
    )
    parser.add_argument(
        "--drop-titles",
        action="store_true",
        help="Omit articles titled X or a possible Y.",
    )
    parser.add_argument("--details", action="store_true", help="Show each prediction.")
    parser.add_argument(
        "--trace",
        metavar="X",
        help="Show prefix gaps and transfer counts for a visible subject.",
    )
    parser.add_argument(
        "--audit",
        action="store_true",
        help="Audit split roles against full articles after scoring.",
    )
    args = parser.parse_args()
    if args.audit and args.ends not in {"both", "transfer"}:
        parser.error("The support audit requires a split second pass (--ends).")
    panels = [
        dict(
            row.split("\t", 1) for row in path.read_text(encoding="utf-8").splitlines()
        )
        for path in PANELS
    ]
    subjects = {x for panel in panels for x in panel}
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as folder:
        table = Projection(
            args.source,
            Path(folder),
            subjects,
            args.drop_titles,
            ends=args.ends in {"both", "discovery"},
        )
        templates = [TEMPLATE, CONTRAST] if args.contrast else [TEMPLATE]
        plans = table.discover(
            templates, [list(panel) for panel in panels], trace=args.trace
        )
        table.ends = args.ends in {"both", "transfer"}
        table.gather([r for group in plans for r in group])
        hits: set[str] = set()
        for i, panel in enumerate(panels):
            control = plans[1][i] if args.contrast else None
            predictions = table.predict(
                list(panel), plans[0][i], control, trace=args.trace
            )
            correct = evaluate(panel, predictions, details=args.details)
            hits.update(correct["separate"])
        if args.audit:
            audit(table, panels, hits, plans[0][0].cue)


if __name__ == "__main__":
    main()
