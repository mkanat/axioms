"""Test address forms when a speaker follows someone new."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from math import sqrt
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.speech.prepare import DEST

from .observe import END, ENTER, OUT, RETURN, STEPS
from .pairs import (
    LIMIT,
    choose,
    common,
    discover,
    exchanges,
    farther,
    openings,
    order,
    permutation,
    relations,
    rule,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from .observe import Words
    from .pairs import (
        Anchors,
        Counts,
        Dyad,
        Exchange,
        History,
        Record,
    )


def complete(rows: list[Exchange], width: int, first: str) -> Words:
    """Add one occupant at a time in rows still witnessing the entire opening."""
    text = (first,)
    found = rows
    while len(text) < STEPS and text[-1] != END:
        j = width + len(text)
        found = [r for r in found if r.words[j - 1] == text[-1]]
        text += (order(Counter(r.words[j] for r in found))[0],)
    return text


class Frame:
    """Columns relative to Start in all earlier matches of one prompt."""

    def __init__(self, prefix: Words, rows: list[Exchange], anchors: Anchors) -> None:
        """Record all observed answers, including every alternative to the two Masses."""
        self.prefix = prefix
        k = len(prefix)
        self.common = order(Counter(r.words[k] for r in rows))[0]
        self.tails = {
            w: complete(rows, k, w)
            for w in (self.common, anchors.first, anchors.second)
        }
        self.seen = {r.words[: k + STEPS] for r in rows}
        self.following: dict[str, Counter[bool]] = defaultdict(Counter)
        by: dict[tuple[int, str], Counter[str]] = defaultdict(Counter)
        for r in rows:
            match = len(r.words) > k + 1 and r.words[k + 1] in anchors.following
            self.following[r.pattern][match] += 1
            self.following[""][match] += 1
            for j, key in enumerate(self.groups(r)):
                by[(j, key)][r.words[k]] += 1
        self.baselines = {key: order(c)[0] for key, c in by.items()}

    def expect(self, pattern: str) -> bool:
        """Expect an anchor at +2 only from a training majority for this prompt."""
        counts = self.following.get(pattern)
        if counts is None or counts.total() < 20:
            counts = self.following[""]
        return counts[True] > counts[False]

    @staticmethod
    def groups(r: Exchange) -> Words:
        """Match a speaker, previous speaker, directed pair or recent identity order."""
        return r.speaker, r.previous, r.speaker + " " + r.previous, r.pattern

    def controls(self, r: Exchange) -> Words:
        """Fall back to the unrestricted prompt when no prior match exists."""
        return tuple(
            self.baselines.get((j, key), self.common)
            for j, key in enumerate(self.groups(r))
        )


class Route(NamedTuple):
    """A second use of the rule after the direct alignment abstains."""

    word: str
    reverse: str
    strict: str
    shuffled: Counter[str]
    shared: bool
    voted: bool


class Case(NamedTuple):
    """All forecasts for one turn. No hidden words are required to compute them."""

    turn: Exchange
    frame: Frame
    baseline: Words
    answer: Words
    other: Words
    shuffle: Counter[str]
    voted: bool
    new: bool
    route: Route | None

    @property
    def recursive(self) -> Words:
        """Only new pairs without a direct vote can have a second choice."""
        return self.frame.tails[self.route.word] if self.route else self.answer

    @property
    def selective(self) -> Words:
        """The alternative using the expected position of the next anchor."""
        return self.answer if self.frame.expect(self.turn.pattern) else self.baseline

    @property
    def gold(self) -> Words:
        """Held-out positions for scoring only."""
        k = len(self.frame.prefix)
        return self.turn.words[k : k + STEPS]

    def hits(self) -> tuple[int, ...]:
        """Compare exact predictions including unexpected third words."""
        return tuple(
            int(w == self.gold[0])
            for w in (
                self.baseline[0],
                self.answer[0],
                *self.other,
                self.selective[0],
                self.recursive[0],
            )
        )

    def change(self) -> int:
        """Difference in next-position hits on this pair of forecasts."""
        return int(self.answer[0] == self.gold[0]) - int(
            self.baseline[0] == self.gold[0]
        )


class Evidence(NamedTuple):
    """Earlier speaker relationships and the training rule for combining them."""

    anchors: Anchors
    history: Record
    wider: History
    votes: Counts
    seen: set[Dyad]

    def shuffled(self, counts: Counts, base: str) -> Counter[str]:
        """Keep track of when abstention and a vote yield the same prediction."""
        outcomes: Counter[str] = Counter()
        for result, n in permutation(counts, self.votes).items():
            outcomes[self.anchors.word(result, base)] += n
        return outcomes

    def extend(self, t: Exchange, base: str, counts: Counts) -> Route:
        """Use the same table for a missing relationship, then vote once per Z."""
        x, y = t.speaker, t.previous
        extra = farther(self.history.either, x, y, self.votes)
        reverse = farther(self.history.either, y, x, self.votes)
        strict = farther(self.history.either, x, y, self.votes, self.seen)
        pick = choose(extra, self.votes)
        return Route(
            self.anchors.word(pick, base),
            self.anchors.word(choose(reverse, self.votes), base),
            self.anchors.word(choose(strict, self.votes), base),
            self.shuffled(extra, base),
            bool(sum(counts)),
            bool(pick),
        )

    def forecast(self, t: Exchange, frame: Frame) -> Case:
        """Look up the two identities independently against shared third people."""
        if t.words != frame.prefix:
            raise ValueError("Only a matched opening may be supplied to the writer")
        x, y = t.speaker, t.previous
        base = frame.common

        def token(result: int) -> str:
            return self.anchors.word(result, base)

        def align(history: History) -> str:
            return token(choose(common(history, x, y), self.votes))

        counts = common(self.history.either, x, y)
        choice = choose(counts, self.votes)
        fresh = t.pair not in self.seen
        other = (
            *frame.controls(t),
            token(self.history.either.get(x, {}).get(y, 0)),
            align(self.history.current),
            align(self.history.previous),
            token(-choice),
            align(self.wider),
        )
        return Case(
            t,
            frame,
            frame.tails[base],
            frame.tails[token(choice)],
            other,
            self.shuffled(counts, base),
            bool(choice),
            fresh,
            self.extend(t, base, counts) if fresh and not choice else None,
        )


def summarize(name: str, group: list[Case]) -> None:
    """Give coverage, hit counts, the exact shuffle expectation and paired changes."""
    if not group:
        print(name, 0)
        return
    exact = [sum(items) for items in zip(*(r.hits() for r in group), strict=True)]
    shuffled = sum(r.shuffle[r.gold[0]] / r.shuffle.total() for r in group)
    wins = sum(r.change() > 0 for r in group)
    losses = sum(r.change() < 0 for r in group)
    print(
        name,
        len(group),
        sum(r.voted for r in group),
        *exact,
        f"{shuffled:.2f}",
        wins,
        losses,
    )


def continuation(items: list[Case]) -> None:
    """Score newly emitted columns without requiring the answer to start a certain way."""
    for n in (2, 4, STEPS):
        valid = [c for c in items if len(c.gold) >= n and END not in c.gold[:n]]
        pooled = sum(c.baseline[:n] == c.gold[:n] for c in valid)
        third = sum(c.answer[:n] == c.gold[:n] for c in valid)
        selective = sum(c.selective[:n] == c.gold[:n] for c in valid)
        recursive = sum(c.recursive[:n] == c.gold[:n] for c in valid)
        print("Exact", n, len(valid), pooled, third, selective, recursive)


def blocked(group: list[Case], key: Callable[[Exchange], str], name: str) -> None:
    """Compare equal-weight blocks, preserving all words and prior turn counts."""
    pieces: dict[tuple[str, Words], list[Case]] = defaultdict(list)
    changes: dict[str, list[int]] = defaultdict(list)
    for row in group:
        pieces[(key(row.turn), row.frame.prefix)].append(row)
        changes[key(row.turn)].append(row.change())
    total = sum(sum(values) for values in changes.values())
    deleted = [
        (total - sum(values)) / (len(group) - len(values))
        for values in changes.values()
    ]
    m = len(deleted)
    center = fmean(deleted)
    se = sqrt((m - 1) / m * sum((v - center) ** 2 for v in deleted))
    print(
        "Change pp", name, m, f"{100 * total / len(group):.3f}", "SE", f"{100 * se:.3f}"
    )
    blocks: list[tuple[float, float, float]] = []
    covered = 0
    for part in pieces.values():
        if len({r.turn.pair for r in part}) < 2:
            continue
        n = len(part)
        covered += n
        tally = Counter(r.answer[0] for r in part)
        shuffled = sum(tally[r.gold[0]] for r in part) / n**2
        pooled = sum(r.baseline[0] == r.gold[0] for r in part) / n
        third = sum(r.answer[0] == r.gold[0] for r in part) / n
        blocks.append((pooled, third, shuffled))
    if blocks:
        percent = [f"{100 * fmean(v):.2f}" for v in zip(*blocks, strict=True)]
        print("Same prompt", name, len(blocks), covered, *percent)


def recursion(group: list[Case]) -> None:
    """Audit the additional decisions among previously unresolved new pairs."""
    rows: dict[str, list[tuple[Case, Route]]] = defaultdict(list)
    for case in group:
        if route := case.route:
            rows["all"].append((case, route))
            if not route.shared:
                rows["no common"].append((case, route))
            if len(route.shuffled) > 1:
                rows["changeable"].append((case, route))
    print("Recursion n voted pooled recursive reverse strict shuffled")
    for name, items in rows.items():
        plain = sum(c.baseline[0] == c.gold[0] for c, r in items)
        extra = sum(r.word == c.gold[0] for c, r in items)
        rev = sum(r.reverse == c.gold[0] for c, r in items)
        strict = sum(r.strict == c.gold[0] for c, r in items)
        expected = sum(r.shuffled[c.gold[0]] / r.shuffled.total() for c, r in items)
        print(
            "Recursive",
            name,
            len(items),
            sum(r.voted for c, r in items),
            plain,
            extra,
            rev,
            strict,
            f"{expected:.2f}",
        )


def sections() -> dict[str, set[str]]:
    """Collect all training debate IDs, including isolated turns, for one check."""
    memberships: dict[str, set[str]] = defaultdict(set)
    with (DEST / "train.meta").open(encoding="utf-8") as stream:
        for line in stream:
            _, _, debate, identity, *_ = line.split("\t")
            memberships[identity].add(debate)
    return memberships


def breakdown(cases: list[Case], anchors: Anchors) -> None:
    """Report the primary new-pair test and checks fixed before looking at it."""
    print(
        "n voted pooled third current previous pair order pairAnchor samePrevious sameCurrent opposite wider selective recursive shuffled wins losses"
    )
    summarize("All", cases)
    continuation(cases)
    summarize("Seen pair", [r for r in cases if not r.new])
    new = [r for r in cases if r.new]
    summarize("New pair", new)
    continuation(new)
    recursion(new)
    summarize("Voted", [r for r in new if r.voted])
    summarize("Changeable", [r for r in new if len(r.shuffle) > 1])
    earliest: dict[Dyad, Case] = {}
    for r in new:
        earliest.setdefault(r.turn.pair, r)
    summarize("First eligible per pair", list(earliest.values()))
    meetings = sections()
    summarize(
        "No common section",
        [
            r
            for r in new
            if meetings[r.turn.previous].isdisjoint(meetings[r.turn.speaker])
        ],
    )
    summarize(
        "New six",
        [
            r
            for r in new
            if r.turn.words[: len(r.frame.prefix) + STEPS] not in r.frame.seen
        ],
    )
    for code in (RETURN, ENTER):
        summarize(code, [r for r in new if r.turn.pattern == code])
    for house in ("commons", "lords"):
        summarize(house, [r for r in new if house in r.turn.debate])
    summarize("Expected anchor", [r for r in new if r.frame.expect(r.turn.pattern)])
    summarize(
        "No expected anchor", [r for r in new if not r.frame.expect(r.turn.pattern)]
    )
    print(
        "Outside both",
        sum(r.gold[0] not in {anchors.first, anchors.second} for r in new),
    )
    for anchored in (True, False):
        summarize(
            f"Following anchor {anchored}",
            [
                r
                for r in new
                if (len(r.gold) > 1 and r.gold[1] in anchors.following) == anchored
            ],
        )
    print("Within blocks. groups rows pooled% third% permuted%")
    blocked(new, lambda t: t.speaker, "current")
    blocked(new, lambda t: t.previous, "previous")
    blocked(new, lambda t: t.debate, "debate")
    print("All selected openings, new pairs only")
    for prefix in sorted({c.frame.prefix for c in cases}):
        summarize(" ".join(prefix), [r for r in new if r.frame.prefix == prefix])


def traces(cases: list[Case], evidence: Evidence, prompt: Words) -> None:
    """Show the first win and loss for the most frequent training prompt."""
    print("Trace prompt", *prompt)
    shown: set[tuple[bool, str]] = set()
    for case in cases:
        if not case.new or case.frame.prefix != prompt:
            continue
        proposed = case.recursive if case.route else case.answer
        gain = int(proposed[0] == case.gold[0]) - int(case.baseline[0] == case.gold[0])
        if not gain:
            continue
        key = bool(case.route), "win" if gain > 0 else "loss"
        if key in shown:
            continue
        shown.add(key)
        t = case.turn
        history = evidence.history.either
        counts = (
            farther(history, t.speaker, t.previous, evidence.votes)
            if case.route
            else common(history, t.speaker, t.previous)
        )
        print(
            "Recursive" if case.route else "Direct",
            key[1],
            "row",
            t.row,
            "previous then current",
            t.previous,
            t.speaker,
            "columns",
            *counts,
            "pooled",
            *case.baseline,
            "proposed",
            *proposed,
            "actual first",
            case.gold[0],
        )


def run(part: str) -> None:
    """Build all anchors and open prompts on the six training years."""
    train = list(exchanges("train"))
    anchors = discover(train)
    groups = openings(train, anchors)
    n = sum(map(len, groups.values()))
    print("Training switches", len(train), "prompts", len(groups), "rows", n)
    if any(anchors.read(r.words, 1) for rows in groups.values() for r in rows):
        raise ValueError("Prompt rows overlap initial relation evidence")
    history = relations(train, anchors, 1)
    wider = relations(train, anchors, LIMIT)
    evidence = Evidence(
        anchors, history, wider.either, rule(history.either), {r.pair for r in train}
    )
    frames = {p: Frame(p, group, anchors) for p, group in groups.items()}
    cases: list[Case] = []
    eligible = 0
    for t in exchanges(part):
        eligible += 1
        for k in range(1, min(len(t.words), LIMIT + 1)):
            frame = frames.get(t.words[:k])
            if frame:
                cases.append(
                    evidence.forecast(t._replace(words=t.words[:k]), frame)._replace(
                        turn=t
                    )
                )
                break
    print(part, "switches", eligible, "selected", len(cases))
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{part}-addresses.tsv"
    with path.open("w", encoding="utf-8") as stream:
        for c in cases:
            print(
                c.turn.row,
                len(c.frame.prefix),
                int(c.new),
                int(c.voted),
                *c.other,
                c.selective[0],
                c.recursive[0],
                " ".join(c.baseline),
                " ".join(c.answer),
                file=stream,
                sep="\t",
            )
    print("Forecasts", path.name, sha256(path.read_bytes()).hexdigest())
    breakdown(cases, anchors)
    traces(cases, evidence, max(groups, key=lambda p: len(groups[p])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=("dev", "test"), required=True)
    run(parser.parse_args().part)
