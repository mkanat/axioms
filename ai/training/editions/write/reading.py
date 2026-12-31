"""Create and score masked readings of complete new utterances."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.ledger import new_words, trials
from ai.training.editions.write.run import END, HERE, OUT, WIDE
from ai.training.editions.write.start import FRESH, TRANSFERS, starts

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.editions.write.ledger import Record
    from ai.training.editions.write.run import Seq

ARMS = ("align", "limited", "strong", "reference")
ROOT = OUT / "blind"
VOTES = HERE / "ballots.tsv"
LIMIT = 24
BATCH = 96


def code(s: str) -> str:
    """Set a fixed order independently of file enumeration."""
    return sha256(s.encode()).hexdigest()


def sample(split: str) -> Iterator[tuple[str, Record]]:
    """Take disjoint, unfiltered and output-conditioned groups of held-out verses."""
    exclude = flagged(split)
    if split == "test":
        exclude.update(flagged(split, "dev"))
    pool = [
        t
        for t in trials(TRANSFERS[0], split)
        if t.q == WIDE
        and min(len(t.x), len(t.y)) >= 2 * WIDE
        and t.x != t.y
        and t.row not in exclude
    ]
    pool.sort(key=lambda t: code(f"complete-{t.row}"))
    probe = [
        t
        for t in pool[BATCH:]
        if len(new_words(t.strong, t.x, t.prefix)) >= 2
        and t.strong != t.answer("limited")
    ]
    if min(len(pool), len(probe)) < BATCH:
        raise ValueError("Not enough complete responses")
    for t in pool[:BATCH]:
        yield "natural", t
    for t in probe[:BATCH]:
        yield "added", t


class Task(NamedTuple):
    """Several writers face exactly the same opening and requested style."""

    group: str
    t: Record

    @property
    def source(self) -> str:
        """Prevent a reader from seeing any other output for the same item."""
        return ("verse" if self.group in {"natural", "added"} else "probe") + str(
            self.t.row
        )

    @property
    def key(self) -> str:
        """Identify an output for replay."""
        return self.group + "-" + str(self.t.q) + "-" + str(self.t.row)

    def proposal(self, name: str) -> Seq:
        """Obtain the whole text after the prefix, including the visible end symbol."""
        if name == "reference":
            return self.t.actual
        return self.t.answer(name)

    def line(self, reply: Seq) -> str:
        """Only the requested style, source, visible beginning and proposed ending."""
        if not reply or reply[-1] != END or END in reply[:-1]:
            raise ValueError("Incomplete reply in a reader sample")
        destination = "earlier" if self.group == "older" else "current"
        return "\t".join(
            (
                destination,
                " ".join(self.t.x),
                " ".join(self.t.prefix) or "-",
                " ".join(reply[:-1]) or "-",
            )
        )


def tasks() -> Iterator[Task]:
    """Keep both directions and both visible lengths for every independent probe."""
    for name, t in sample("test"):
        yield Task(name, t)
    for d, name in zip(TRANSFERS, ("modern", "older"), strict=True):
        for t in starts(d, FRESH):
            yield Task(name, t)


@dataclass(frozen=True)
class Item:
    """Every identical display for a task receives the same verdict."""

    source: str
    key: str
    arms: tuple[str, ...]
    line: str


def items(questions: Iterable[Task]) -> Iterator[Item]:
    """Collapse repeated outputs on the same opening before distributing."""
    for q in questions:
        rendered: dict[str, list[str]] = defaultdict(list)
        for method in ARMS:
            rendered[q.line(q.proposal(method))].append(method)
        for line, arms in rendered.items():
            yield Item(q.source, q.key, tuple(arms), line)


class Entry(NamedTuple):
    """One display with no accessible method key in a numbered packet."""

    name: str
    packet: str
    token: str
    display: Item


def packets(data: list[Item]) -> Iterator[Entry]:
    """Balance packet sizes and reorder each independent reading."""
    for name in ("a", "b"):
        group_order = sorted(data, key=lambda t: code(name + t.source))
        groups = [list(g) for _, g in groupby(group_order, lambda t: t.source)]
        n = max(*map(len, groups), (len(data) + LIMIT - 1) // LIMIT)
        parts: dict[int, list[Entry]] = defaultdict(list)
        count = 0
        for group in groups:
            for item in sorted(group, key=lambda t: code(name + t.key + t.line)):
                k = count % n
                number = name + str(k).zfill(3)
                token = code("display/" + name + "/" + item.key + "/" + item.line)[:9]
                parts[k].append(Entry(name, number, token, item))
                count += 1
        for i in range(n):
            batch = parts[i]
            if len(batch) > LIMIT or len({r.display.source for r in batch}) != len(
                batch
            ):
                raise ValueError("Repeated source")
            yield from sorted(batch, key=lambda r: code(r.token + "order"))


def prepare(entries: list[Entry]) -> None:
    """Store each masked packet separately with no answer key nearby."""
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, group in groupby(entries, lambda e: e.packet):
        with (ROOT / (name + ".txt")).open("w", encoding="utf-8") as f:
            for r in group:
                print(r.token, r.display.line, sep="\t", file=f)
    print(len({e.packet for e in entries}), "packets", len(entries), "displays")


def votes(path: Path) -> dict[str, str]:
    """Reject duplicates, omissions and malformed judgments."""
    replies = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        token, decision = line.split()
        if token in replies or len(decision) != 3 or not set(decision) <= {"1", "0"}:
            raise ValueError("Invalid vote")
        replies[token] = decision
    return replies


def gather(entries: list[Entry]) -> None:
    """Collect the individual files, checking their tokens against each packet."""
    with VOTES.open("w", encoding="utf-8") as f:
        for name, group in groupby(entries, lambda e: e.packet):
            results = votes(ROOT / (name + ".votes"))
            for item in group:
                print(item.token, results.pop(item.token), sep="\t", file=f)
            if results:
                raise ValueError("Unrecognized vote")


def adjudicate(
    entries: list[Entry], choices: dict[str, str]
) -> dict[tuple[str, str, str], str]:
    """Require two separate readings even of exact copies of the reference."""
    if len(choices) != len(entries):
        raise ValueError("Missing votes")
    return {
        (e.display.key, method, e.name): choices[e.token]
        for e in entries
        for method in e.display.arms
    }


def score(questions: list[Task], choices: dict[tuple[str, str, str], str]) -> None:
    """Report strict agreement and both-sided comparisons by task."""
    table: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for task in questions:
        panel = task.group + "-" + str(task.t.q)
        passes = {}
        for method in ARMS:
            x, y = (choices[(task.key, method, k)] for k in ("a", "b"))
            p = table[(panel, method)]
            p["n"] += 1
            p["exact"] += task.proposal(method) == task.t.actual
            p["new"] += (
                len(new_words(task.proposal(method), task.t.x, task.t.prefix)) >= 2
            )
            for i, criterion in enumerate(("flow", "same", "style")):
                p[criterion] += x[i] == y[i] == "1"
                p["d_" + criterion] += x[i] != y[i]
            p["both"] += x[:2] == y[:2] == "11"
            passes[method] = x == y == "111"
            p["all"] += passes[method]
            p["all_new"] += (
                passes[method]
                and len(new_words(task.proposal(method), task.t.x, task.t.prefix)) >= 2
            )
        for method, win in passes.items():
            table[(panel, method)]["gains"] += passes["strong"] and not win
            table[(panel, method)]["losses"] += win and not passes["strong"]
    heads = (
        "n",
        "exact",
        "new",
        "flow",
        "same",
        "style",
        "both",
        "all",
        "all_new",
        "gains",
        "losses",
        "d_flow",
        "d_same",
        "d_style",
    )
    print("panel", "writer", *heads, sep="\t")
    for (panel, method), p in table.items():
        print(panel, method, *(p[h] for h in heads), sep="\t")


def run(action: str) -> None:
    """Recreate the contribution of each packet from the original files."""
    questions = list(tasks())
    entries = list(packets(list(items(questions))))
    if len({e.token for e in entries}) != len(entries):
        raise ValueError("Repeated reader ID")
    if action == "prepare":
        prepare(entries)
    elif action == "gather":
        gather(entries)
    else:
        score(questions, adjudicate(entries, votes(VOTES)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "gather", "score"])
    run(parser.parse_args().action)
