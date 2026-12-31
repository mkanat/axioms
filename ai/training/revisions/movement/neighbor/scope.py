"""Separate editorial coverage of an interval from exact agreement about its movement."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.revisions.movement.data import Pieces, pairs
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.neighbor.width import LIMIT, WIDTHS, forecast
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.write import bounded, count, surface

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.movement.data import Pair, Words


class Request(NamedTuple):
    """One packed decision per opening, with old X width and new Y alternatives."""

    row: int
    at: int
    x: int
    neighbor: int
    widths: tuple[int, ...]

    @property
    def start(self) -> int:
        """Find the first Mass of Y in the original opening."""
        return self.at + 1 + self.x


def requests(path: Path) -> Iterator[Request]:
    """Require all competing widths to fall within the search horizon."""
    last = (-1, -1)
    with path.open(encoding="ascii") as f:
        for line in f:
            i, at, x, b, *w = map(int, line.split())
            if (i, at) <= last or len(w) != len(WIDTHS) or min(w) < 1 or max(w) > LIMIT:
                raise ValueError("Malformed boundary answer")
            last = (i, at)
            yield Request(i, at, x, b, tuple(w))


ALTERNATIVES = ("", "learned", "cap_related")
FIELDS = (
    "n",
    "match",
    "different",
    "win",
    "lose",
    *(
        f"{label}_{name}"
        for label in ALTERNATIVES[1:]
        for name in ("different", "win", "lose")
    ),
)


class Table:
    """Count paired wins and losses against the three original proposals."""

    def __init__(self) -> None:
        """Allocate rows by group and width procedure."""
        self.entries: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)

    def add(self, group: str, req: Request, acceptable: set[int]) -> None:
        """Record zero credit when no proposal is acceptable."""
        for method, w in zip(WIDTHS, req.widths, strict=True):
            c = self.entries[(group, method)]
            c["n"] += 1
            c["match"] += w in acceptable
            for label in ALTERNATIVES:
                baseline = req.widths[WIDTHS.index(label or "capitals")]
                prefix = label + "_" if label else ""
                c[prefix + "different"] += w != baseline
                c[prefix + "win"] += w in acceptable and baseline not in acceptable
                c[prefix + "lose"] += w not in acceptable and baseline in acceptable

    def save(self, path: Path) -> None:
        """Store only aggregate statistics."""
        with path.open("w", encoding="ascii") as f:
            print("group", "method", *FIELDS, sep="\t", file=f)
            for (group, method), c in sorted(self.entries.items()):
                print(
                    group,
                    method,
                    *(c[k] for k in FIELDS),
                    sep="\t",
                    file=f,
                )


def ambiguity(records: Table, examples: list[tuple[str, int, int, Request]]) -> None:
    """Identify first Masses shared across link widths and target IDs after prediction."""
    widths: defaultdict[str, set[int]] = defaultdict(set)
    uses: defaultdict[str, set[int]] = defaultdict(set)
    volume: Counter[str] = Counter()
    for word, width, target, _ in examples:
        widths[word].add(width)
        uses[word].add(target)
        volume[word] += 1
    common = {w for w, _ in volume.most_common(3)}
    for word, width, _, req in examples:
        if len(widths[word]) > 1 and len(uses[word]) > 1:
            records.add("ambiguous", req, {width})
        if word not in common:
            records.add("other_first", req, {width})
        records.add("uncut", req, set(range(width, LIMIT + 1)))
        records.add("overrun", req, set(range(width + 1, LIMIT + 1)))


def links(trial: Experiment) -> None:
    """Open label files only after all plain-text choices have been saved."""
    records = Table()
    seen: set[Words] = set()
    first = set()
    total = 0
    examples: list[tuple[str, int, int, Request]] = []
    with Paragraphs(trial.split) as source, References(trial.split) as labels:
        for req in requests(trial.directory / f"{trial.split}.prose.widths"):
            total += 1
            row = tuple(source.text(req.row).split())
            if req.start + max(req.widths) > len(row):
                raise ValueError("Outside paragraph")
            page = source.by_row(req.row).page
            spans = labels.links(req.row)
            safe = {
                w
                for w in range(1, LIMIT + 1)
                if not any(link.start < req.start + w < link.stop for link in spans)
            }
            records.add("safe_right_edge", req, safe)
            for link in spans:
                if req.start != link.start:
                    continue
                phrase = row[link.start : link.stop]
                examples.append((phrase[0], len(phrase), link.target, req))
                records.add("linked", req, {len(phrase)})
                key = "single" if len(phrase) == 1 else "multiple"
                records.add(key, req, {len(phrase)})
                if phrase not in seen:
                    records.add("distinct", req, {len(phrase)})
                    seen.add(phrase)
                if page not in first:
                    records.add("first", req, {len(phrase)})
                    first.add(page)
                if len(phrase) > LIMIT:
                    records.add("beyond", req, {len(phrase)})
                if req.widths[8] != req.widths[9]:
                    records.add("origin_changes", req, {len(phrase)})
    ambiguity(records, examples)
    records.save(trial.directory / f"{trial.split}.scope.tsv")
    print(
        total,
        "unlabelled proposals,",
        len(seen),
        "different linked phrases on",
        len(first),
        "pages",
    )


class Answers(NamedTuple):
    """Possible widths producing any observed order or the complete shift."""

    both: set[int]
    chosen: set[int]
    exact: set[int]


def truthful(pair: Pair, r: Request, label: tuple[str, str]) -> Answers:
    """Inspect every possible width at this old site only after issuing the reply."""
    before = pair.old
    after = surface((START, *pair.new, END))
    old = surface((START, *before, END))
    x = before[r.at + 1 : r.start]
    if before[r.at] != label[0] or r.start + max(r.widths) > len(before):
        raise ValueError("Invalid site")
    hits = Answers(set(), set(), set())
    for end in range(r.start + 1, min(len(before), r.start + LIMIT) + 1):
        y = before[r.start : end]
        for i, mass in enumerate(label):
            p = Pieces((label[0],), x, (), y, (), (mass,), (), ())
            loc = bounded(before, r.at, p, p.new)
            if count(old, bounded(before, r.at, p, p.old)) != 1 or count(old, loc):
                continue
            if count(after, loc):
                hits.both.add(len(y))
                if i == r.neighbor:
                    hits.chosen.add(len(y))
                    if before[: r.at] + p.new + before[end:] == pair.new:
                        hits.exact.add(len(y))
    return hits


def movements(trial: Experiment) -> None:
    """Ask if any learned width moves the entire interval as in the later article."""
    records = Table()
    change = Changes(trial.movements)
    it = requests(trial.directory / f"{trial.split}.old.widths")
    request = next(it, None)
    with trial.paired(trial.split).open(encoding="utf-8") as f:
        for i, pair in enumerate(pairs(f)):
            while request and request.row == i:
                hits = truthful(pair, request, change.label)
                records.add("all", request, hits.chosen)
                records.add("complete", request, hits.exact)
                if hits.both:
                    records.add("width_only", request, hits.both)
                    records.add("with_neighbor", request, hits.chosen)
                    if 1 not in hits.both:
                        records.add("requires_multiple", request, hits.both)
                request = next(it, None)
    if request is not None:
        raise ValueError("Trailing decision")
    records.save(trial.directory / f"{trial.split}.travel.tsv")


def main() -> None:
    """Publish proposals separately from both scoring passes."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("issue", "check"))
    p.add_argument("corpus", choices=("old", "prose"))
    p.add_argument("--split", choices=("dev", "test"), default="dev")
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    if a.pilot and a.split == "test":
        p.error("The pilot is development only")
    trial = Experiment("leads", a.split, a.pilot)
    if a.action == "issue":
        forecast(trial, linked=a.corpus == "prose")
    elif a.corpus == "old":
        movements(trial)
    else:
        links(trial)


if __name__ == "__main__":
    main()
