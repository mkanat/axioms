"""Count whole descriptions and positions through End after sealing the answers."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from itertools import islice
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.encode import DATA, root
from ai.training.descriptions.write.run import digest

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import TextIO


type Words = tuple[str, ...]


class Answer(NamedTuple):
    """Separate missing answers, immediate End and the last words before a limit."""

    state: str
    words: Words

    def start(self) -> str:
        """Treat End as an observed position even without any new words."""
        if self.state == "pass":
            return "<none>"
        if self.words:
            return self.words[0]
        return ""


def answer(line: str, page: int, k: int) -> Answer:
    """Check the assignment of each recorded reply to its opening."""
    r, c, s, w = line.rstrip("\n").split("\t")
    if (
        (int(r), int(c)) != (page, k)
        or s not in {"end", "limit", "pass"}
        or (s == "pass" and w)
    ):
        raise ValueError((page, k, line))
    return Answer(s, tuple(w.split()))


def articles(split: str, *, pilot: bool = False) -> Iterator[tuple[Words, Words]]:
    """Read only the labelled split at the appointed scoring step."""
    with (
        (DATA / f"{split}.first.txt").open(encoding="utf-8") as a,
        (DATA / f"{split}.clean.txt").open(encoding="utf-8") as b,
    ):
        for x, y in islice(zip(a, b, strict=True), 1000 if pilot else None):
            yield tuple(x.casefold().split()), tuple(y.casefold().split())


def verify(path: Path) -> None:
    """Check the digest of each answer file before alignment."""
    for row in path.read_text(encoding="utf-8").splitlines():
        sha, name = row.split("  ", 1)
        if sha != digest(Path(name)):
            raise ValueError(name)


@dataclass(slots=True)
class Figures:
    """Track paired gains and losses on consecutive requests of a single page."""

    n: int = 0
    pages: int = 0
    first: int = 0
    exact: int = 0
    changes: int = 0
    win1: int = 0
    loss1: int = 0
    gains: int = 0
    losses: int = 0
    end: int = 0
    immediate: int = 0
    early: int = 0
    pass_count: int = 0
    limited: int = 0
    length: int = 0
    up: int = 0
    down: int = 0
    previous: int = -1
    pending: int = 0
    favorable: list[int] = field(default_factory=list)

    def close(self) -> None:
        """Retain only positive page differences for the concentration check."""
        self.up += self.pending > 0
        self.down += self.pending < 0
        if self.pending > 0:
            self.favorable.append(self.pending)
        self.pending = 0

    def add(self, r: int, gold: Answer, trial: Answer, prior: Answer) -> None:
        """Keep the two meanings of a changed answer distinct."""
        if self.previous != r:
            self.close()
            self.pages += 1
            self.previous = r
        self.n += 1
        self.first += trial.start() == gold.start()
        self.exact += trial == gold
        self.end += not gold.words
        self.immediate += not gold.words and not trial.start()
        self.early += bool(gold.words) and not trial.start()
        self.pass_count += trial.state == "pass"
        self.limited += trial.state == "limit"
        self.length += trial.state == "end" and len(gold.words) == len(trial.words)
        if trial != prior:
            self.changes += 1
            self.gains += trial == gold
            self.losses += prior == gold
            self.pending += int(trial == gold) - int(prior == gold)
            if trial.start() != prior.start():
                self.win1 += trial.start() == gold.start()
                self.loss1 += prior.start() == gold.start()

    def record(self) -> dict[str, int]:
        """Finish any open article and return a stable set of fields."""
        self.close()
        return {
            "requests": self.n,
            "pages": self.pages,
            "next": self.first,
            "exact": self.exact,
            "different": self.changes,
            "gain_next": self.win1,
            "loss_next": self.loss1,
            "gain": self.gains,
            "loss": self.losses,
            "correct_length": self.length,
            "ends": self.end,
            "exact_end": self.immediate,
            "early_end": self.early,
            "passed": self.pass_count,
            "limited": self.limited,
            "pages_up": self.up,
            "pages_down": self.down,
            "net_without_best_ten": self.gains
            - self.losses
            - sum(sorted(self.favorable, reverse=True)[:10]),
        }


type Panel = dict[tuple[str, str], Figures]


def write(path: Path, panel: Panel) -> None:
    """Output counts in the same order for every comparison."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["group", "rule", *Figures().record()])
        for (group, name), result in sorted(panel.items()):
            writer.writerow([group, name, *result.record().values()])


def groups(p: Words, d: Words, k: int, *, blank: bool) -> Iterable[str]:
    """Keep all requests while isolating the primary sample of paired pages."""
    yield "all"
    if not p or not d:
        return
    yield "pairs"
    if not blank:
        yield "stop" if k == len(d) else "before"
        return
    if len(d) >= 6:
        yield "long"
    if any(p[j : j + len(d)] == d for j in range(len(p) - len(d) + 1)):
        yield "in_prompt"
    else:
        yield "outside"


def update(
    panel: Panel, group: str, r: int, truth: Answer, predictions: dict[str, Answer]
) -> None:
    """Add one real answer to every comparison in a panel."""
    old = predictions["shared"]
    for rule, value in predictions.items():
        panel[(group, rule)].add(r, truth, value, old)


def trial(files: dict[str, TextIO], r: int, k: int) -> dict[str, Answer]:
    """Consume one response from every writer, preserving request identity."""
    return {name: answer(next(f), r, k) for name, f in files.items()}


def measure(base: Path, split: str, mode: str, *, pilot: bool = False) -> Panel:
    """Every published answer in the seal must be used, once and in order."""
    path = base / f"{split}.{mode}.sha256"
    verify(path)
    files: dict[str, TextIO] = {}
    panel: Panel = defaultdict(Figures)
    with ExitStack() as stack:
        for line in path.read_text(encoding="utf-8").splitlines():
            source = Path(line.split("  ", 1)[1])
            if source.name.endswith(f".{mode}.tsv"):
                name = source.name.split(".")[1]
                files[name] = stack.enter_context(source.open(encoding="utf-8"))
        for r, (p, d) in enumerate(articles(split, pilot=pilot)):
            for k in range(1) if mode == "blank" else range(1, len(d) + 1):
                replies = trial(files, r, k)
                if not d:
                    continue
                gold = Answer("end", d[k:])
                for group in groups(p, d, k, blank=mode == "blank"):
                    update(panel, group, r, gold, replies)
        if any(f.readline() for f in files.values()):
            raise ValueError("Unused replies")
    return panel


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("blank", "prefix"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot is development only")
    directory = root(pilot=args.pilot)
    results = measure(directory, args.split, args.mode, pilot=args.pilot)
    write(directory / f"{args.split}.{args.mode}.scores.tsv", results)
    for (group, rule), row in sorted(results.items()):
        if group == "pairs":
            print(rule, row.first, row.exact, row.gains, row.losses)
