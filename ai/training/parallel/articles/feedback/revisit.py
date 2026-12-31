"""Allow each emitted token to become a new origin for earlier-row alignment."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.endings import complete, transfer
from ai.training.parallel.articles.history.donor import contexts, donors
from ai.training.parallel.articles.origins import END, LIMIT, MAX_PREFIX, OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.origins import Prompt, Rank

WORK = OUT / "feedback"


class Rule(NamedTuple):
    """Specify the group to count at the initial and any subsequent cuts."""

    width: int | None
    repeat: bool = False
    restricted: bool = False
    require_two: bool = False


RULES = {
    "whole": Rule(None),
    "six": Rule(LIMIT),
    "one": Rule(1),
    "whole_again": Rule(None, repeat=True),
    "six_again": Rule(LIMIT, repeat=True),
    "one_again": Rule(1, repeat=True),
    "initial_pool": Rule(1, repeat=True, restricted=True),
    "two_one": Rule(1, repeat=True, require_two=True),
    "two_six": Rule(LIMIT, repeat=True, require_two=True),
}


class Offer(NamedTuple):
    """An earlier paragraph can suggest a full copy or a full transfer."""

    row: int
    suffix: int
    rank: Rank
    original: Row
    answer: Row


def candidates(q: Prompt, previous: dict[int, Row]) -> tuple[Offer, ...]:
    """Preserve the original source order and prefer transfers on a tie."""
    suggestions = []
    for d in donors(q, previous):
        old = d.prompt.tail
        new = transfer(d.prompt)
        for y in (new, old) if old != new else (new,):
            suggestions.append(
                Offer(d.prompt.previous, d.suffix, d.rank, (*old, END), (*y, END))
            )
    return tuple(suggestions)


def choice(
    options: tuple[Offer, ...], width: int | None, check: Row | None = None
) -> Offer | None:
    """Count at most one vote per group and source, then select one complete plan."""
    if not options:
        return None
    sources: dict[Row, set[int]] = defaultdict(set)
    original: dict[Row, set[Row]] = defaultdict(set)
    for op in options:
        y = op.answer[:width]
        sources[y].add(op.row)
        original[y].add(op.original[:width])
    top = max(
        options,
        key=lambda p: (
            p.suffix,
            len(sources[p.answer[:width]]),
            len(original[p.answer[:width]]),
            p.rank,
        ),
    )
    if check is not None and (
        len(sources[top.answer[:width]]) < 2 or check[:width] in sources
    ):
        return None
    return top


def padded(words: Row) -> str:
    """Only compare runs of complete alphabetic tokens after case folding."""
    return " " + " ".join(lexical(words)) + " "


class Emission(NamedTuple):
    """Keep all source changes and count alterations of the current remainder."""

    answer: Row
    revisions: int
    changes: tuple[tuple[int, int], ...]
    outside: bool

    def contributors(self) -> set[int]:
        """Locate the paragraphs selected when each alphabetic answer token was emitted."""
        stops = [i for i, _ in self.changes[1:]] + [len(self.answer)]
        return {
            row
            for (i, row), j in zip(self.changes, stops, strict=True)
            if lexical(self.answer[i:j])
        }


@dataclass
class Origin:
    """Share only computations on identical visible prefixes within this request."""

    q: Prompt
    previous: dict[int, Row]
    memo: dict[Row, tuple[Offer, ...]] = field(default_factory=dict)
    considered: set[int] = field(default_factory=set)
    initial: tuple[Offer, ...] = field(init=False)
    pool: set[int] = field(init=False)
    texts: set[str] = field(init=False)

    def __post_init__(self) -> None:
        """Store all the initial proposals for the later construction diagnostic."""
        self.initial = candidates(self.q, self.previous)
        self.pool = {x.row for x in self.initial}
        if self.q.previous not in self.pool:
            raise ValueError("Missing initial donor")
        self.considered.update(self.pool)
        self.texts = {padded(x.answer) for x in self.initial}

    def revise(self, sent: Row, rest: Row, rule: Rule) -> Offer | None:
        """Use the generated extension itself, including its case and punctuation."""
        if sent not in self.memo:
            visible = self.q._replace(start=self.q.start + sent)
            self.memo[sent] = candidates(visible, self.previous)
        options = self.memo[sent]
        if rule.restricted:
            options = tuple(x for x in options if x.row in self.pool)
        self.considered.update(x.row for x in options)
        return choice(options, rule.width, rest if rule.require_two else None)

    def emit(self, rule: Rule) -> Emission:
        """Reopen the plan only before reaching End and while the opening still fits."""
        old = choice(self.initial, None if rule.require_two else rule.width)
        if old is None:
            raise ValueError("Missing starting plan")
        rest = old.answer
        sent: Row = ()
        changes = [(0, old.row)]
        revisions = 0
        while (
            rule.repeat
            and rest[0] != END
            and len(self.q.start) + len(sent) < MAX_PREFIX
        ):
            sent += rest[:1]
            rest = rest[1:]
            fresh = self.revise(sent, rest, rule)
            if fresh is not None:
                revisions += fresh.answer != rest
                if changes[-1][1] != fresh.row:
                    changes.append((len(sent), fresh.row))
                rest = fresh.answer
        result = sent + rest
        words = lexical(result)
        outside = False
        if len(words) >= 2:
            payload = padded(result)
            outside = not any(payload in text for text in self.texts)
        return Emission(result, revisions, tuple(changes), outside)


class Output(NamedTuple):
    """Preserve the union of every eligible donor set used by any procedure."""

    key: tuple[int, int]
    initial: tuple[int, ...]
    consulted: tuple[int, ...]
    runs: dict[str, Emission]

    @classmethod
    def make(cls, q: Prompt, earlier: dict[int, Row]) -> Output:
        """Construct every ending without any author continuation."""
        origin = Origin(q, earlier)
        runs = {k: origin.emit(rule) for k, rule in RULES.items()}
        for name, result in runs.items():
            if not RULES[name].repeat and (result.outside or result.revisions):
                raise ValueError("Static response departed from the earlier offers")
            if result.revisions > MAX_PREFIX - len(q.start):
                raise ValueError("More than one revision per position")
        for name, control in (
            ("whole_again", "whole"),
            ("six_again", "six"),
            ("one_again", "one"),
            ("initial_pool", "one"),
            ("two_one", "whole"),
            ("two_six", "whole"),
        ):
            if runs[name].answer[0] != runs[control].answer[0]:
                raise ValueError("Feedback cannot change the first position")
        return cls(
            q.key(), tuple(sorted(origin.pool)), tuple(sorted(origin.considered)), runs
        )

    @classmethod
    def read(cls, line: str) -> Output:
        """Check identifiers, complete boundaries, source changes and membership."""
        (row, cut), first, used, predictions = json.loads(line)
        if list(predictions) != list(RULES) or not set(first) <= set(used):
            raise ValueError("Missing procedure or source")
        runs = {}
        for name, (answer, count, steps, fresh) in predictions.items():
            if not answer or answer[-1] != END or END in answer[:-1]:
                raise ValueError("Missing or misplaced End")
            if not steps or steps[0][0] != 0:
                raise ValueError("Missing initial plan")
            last = -1
            for i, r in steps:
                if not last < i < len(answer) or r not in used or r >= row:
                    raise ValueError("Bad source switch")
                last = i
            runs[name] = Emission(
                tuple(answer), count, tuple((i, r) for i, r in steps), fresh
            )
        return cls((row, cut), tuple(first), tuple(used), runs)


def records(split: str) -> Iterator[Output]:
    """Read the unfitted, stored results in request order."""
    with (WORK / split).open(encoding="utf-8") as source:
        for line in source:
            yield Output.read(line)


def write(split: str) -> None:
    """Verify static control equivalence during construction."""
    WORK.mkdir(parents=True, exist_ok=True)
    with (WORK / split).open("w", encoding="utf-8") as f:
        n = 0
        for (q, earlier), (key, control) in zip(
            contexts(split), complete(split), strict=True
        ):
            entry = Output.make(q, earlier)
            if entry.key != key or entry.runs["whole"].answer != control["vote_both"]:
                raise ValueError("Whole-ending control changed")
            f.write(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")
            n += 1
            if n % 1000 == 0:
                print(split, n, flush=True)
        print(split, n, "complete", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    write(cli.parse_args().split)
