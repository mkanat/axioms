"""Use the observed positions of a proposed substitute to choose among exchanges."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.tatoeba import DEST
from ai.training.demonstrated.alignment import (
    LIMIT,
    distinct,
    narrow,
)
from ai.training.rephrase.exchanges import PROFILE, read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.demonstrated.alignment import Table, Text


class Context(NamedTuple):
    """Visible local positions, including the interval to be rewritten."""

    left: str
    old: Text
    right: str


def context(text: Text, at: int, size: int) -> Context:
    """Use empty endpoints for Start and End."""
    return Context(
        text[at - 1] if at else "",
        text[at : at + size],
        text[at + size] if at + size < len(text) else "",
    )


class Option(NamedTuple):
    """A directed change with its depth and training evidence."""

    replacement: Text
    depth: int
    support: float


type Options = dict[Text, list[Option]]


def order(answers: Options) -> Options:
    """Keep signed tie priorities in order, for early exit on a joint match."""
    for values in answers.values():
        values.sort(key=lambda o: (o.depth, -o.support, o.replacement))
    return dict(answers)


def proposals(table: Table, depth: int, *, clean: bool) -> Options:
    """Offer both directions for each accepted interval pair."""
    answers: Options = defaultdict(list)
    include = distinct if clean else narrow
    for (a, b), evidence in table.items():
        if evidence.depth > depth or not include(a, b):
            continue
        answers[a].append(Option(b, evidence.depth, evidence.supports))
        answers[b].append(Option(a, evidence.depth, evidence.supports))
    return order(answers)


def unlinked(*, clean: bool) -> Options:
    """Reuse the independent repeated English frames discovered without links."""
    answers: Options = defaultdict(list)
    include = distinct if clean else narrow
    if PROFILE:
        raise ValueError("Use the unfiltered English control")
    for pair in read():
        if include(pair.x, pair.y):
            score = 2 * pair.frames / (pair.first + pair.second)
            answers[pair.x].append(Option(pair.y, 0, score))
            answers[pair.y].append(Option(pair.x, 0, score))
    return order(answers)


def combine(main: Options, extra: Options, *, priority: int = 3) -> Options:
    """Append unpaired proposals without changing the strength of shared ones."""
    merged: Options = {}
    for source in sorted(main.keys() | extra.keys()):
        values = main.get(source, [])
        known = {v.replacement for v in values}
        merged[source] = values + [
            Option(v.replacement, priority, v.support)
            for v in extra.get(source, [])
            if v.replacement not in known
        ]
    return order(merged)


class Placement(NamedTuple):
    """Two signed neighbors and a single occurrence satisfying both."""

    neighbors: int
    together: bool


class Columns(NamedTuple):
    """Record the two signs and which neighbors occur together."""

    left: set[int]
    right: set[int]
    joint: set[int]


class Positions:
    """Look up the training placements of a proposed Collection."""

    def __init__(self, index: Index | None = None) -> None:
        """Reuse the shared unlinked English training text."""
        self.table = index or Index(DEST / "index")
        self.seen: dict[Text, Columns] = {}
        self.frequency: dict[Text, int] = {}

    def uses(self, phrase: Text) -> int:
        """Count all training occurrences as a frequency control."""
        if phrase not in self.frequency:
            ids = self.table.encode(phrase)
            self.frequency[phrase] = len(self.table.witnesses(ids, len(ids)))
        return self.frequency[phrase]

    def lookup(self, phrase: Text) -> Columns:
        """Use index occurrences, recording Start or End as zero."""
        if phrase in self.seen:
            return self.seen[phrase]
        t = self.table
        ids = t.encode(phrase)
        cols = Columns(set(), set(), set())
        stride = len(t.words)
        for p in t.witnesses(ids, len(ids)):
            left, right = t.text[p - len(ids)], t.text[p + 1]
            cols.left.add(left)
            cols.right.add(right)
            cols.joint.add(left * stride + right)
        self.seen[phrase] = cols
        return cols

    def place(self, span: Context) -> Placement:
        """Count both neighbors separately and then require a joint witness."""
        left, phrase, right = span
        columns = self.lookup(phrase)
        i, j = self.table.encode((left, right))
        both = i >= 0 and j >= 0 and i * len(self.table.words) + j in columns.joint
        return Placement(int(i in columns.left) + int(j in columns.right), both)


type Rank = tuple[int | float, ...]


def rank(query: Context, option: Option, positions: Positions, rule: str) -> Rank:
    """Rank a given proposal without access to a reference or alternative list."""
    name, depth, support = option
    tail = (-depth, support)
    if rule == "count":
        return tail
    if rule == "support":
        return (support, -depth)
    if rule == "common":
        return (positions.uses(name), *tail)
    if rule == "letters":
        left, right = "".join(query.old), "".join(name)
        return (sum(x == y for x, y in zip(left, right, strict=False)), *tail)
    return placement_rank(query, option, positions, rule)


def placement_rank(
    query: Context, option: Option, positions: Positions, rule: str
) -> Rank:
    """Compare individual columns, joint witnesses and reversed positions."""
    name, depth, support = option
    tail = (-depth, support)
    left, right = query.left, query.right
    if rule == "reverse":
        left, right = right, left
    evidence = positions.place(Context(left, name, right))
    if rule == "joint":
        return (int(evidence.together), *tail)
    if rule == "separate":
        return (evidence.neighbors, *tail)
    if rule == "unordered":
        columns = positions.lookup(name)
        left_id, right_id = positions.table.encode((left, right))
        neighbors = sum(
            int(i in columns.left or i in columns.right) for i in (left_id, right_id)
        )
        backward = positions.place(Context(right, name, left))
        return (int(evidence.together or backward.together), neighbors, *tail)
    if rule == "tie":
        return (*tail, int(evidence.together), evidence.neighbors)
    return (int(evidence.together), evidence.neighbors, *tail)


def choose(query: Context, choices: Options, positions: Positions, rule: str) -> Text:
    """Keep the alphabetical first of any ties, including ties on placement."""
    offered = choices.get(query.old)
    if not offered:
        return ()
    if rule in {"signed", "reverse"}:
        best: Rank = ()
        answer: Text = ()
        for option in offered:
            key = rank(query, option, positions, rule)
            if key > best:
                best = key
                answer = option.replacement
            if key[0]:
                break
        return answer
    return max(
        sorted(offered), key=lambda o: rank(query, o, positions, rule)
    ).replacement


def marked(text: Text) -> Iterator[tuple[int, Context]]:
    """Offer each short source span, without showing the desired replacement."""
    for i in range(len(text)):
        for j in range(1, min(LIMIT, len(text) - i) + 1):
            yield i, context(text, i, j)


def rewrite(
    text: Text, choices: Options, positions: Positions, rule: str
) -> tuple[int, Text, Text] | None:
    """Choose one complete rewrite when the old interval is not marked."""
    best: Rank = ()
    result = None
    if rule != "signed":
        raise ValueError("Open rewriting uses the signed comparison")
    for i, query in marked(text):
        for option in choices.get(query.old, ()):
            key = rank(query, option, positions, rule)
            if key > best:
                best = key
                result = (i, query.old, option.replacement)
            if key[0]:
                break
    return result
