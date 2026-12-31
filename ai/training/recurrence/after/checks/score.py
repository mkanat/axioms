"""Compare ways of choosing continuations after X with earlier decisions frozen."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.after.checks.inventory import AFTER, OUT, PUBLIC

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.after.checks.inventory import Row, Words

POLICIES = ("next", "reverse", "early", "late")
POOLS = ("first", "voters", "span", "same", "mask", "renew")
CONTRASTS = (
    ("prior", "again"),
    ("length", "again"),
    ("keep", "again"),
    ("mask", "renew"),
    ("span", "same"),
    ("span_col", "same_col"),
    ("first", "voters"),
)


def table(split: str, extension: str, *, original: bool = False) -> Iterator[Row]:
    """Read committed choices with no access to the reference."""
    path = (AFTER if original else OUT) / f"{split}.{extension}"
    with path.open(encoding="ascii") as f:
        yield from csv.DictReader(f, delimiter="\t")


class Choice(NamedTuple):
    """A reply with a tie flag for its own ballot."""

    reply: Words
    tied: bool


class Site(NamedTuple):
    """One new position, including all the Masses that had to be right to get there."""

    row: int
    cut: int
    w: int
    reached: bool
    answer: Words

    @property
    def six(self) -> bool:
        """Require six more real tokens after the repeated phrase."""
        return len(self.answer) == 6 and 0 not in self.answer


def numbers(s: str) -> Words:
    """Decode a blank field as the empty continuation."""
    return tuple(map(int, s.split()))


def sites(split: str, kind: str, vocab: dict[str, int]) -> Iterator[Site]:
    """Read the article lead and require correctness through X."""
    current = -1
    line: Words = ()
    with (
        (PUBLIC / f"{split}.txt").open(encoding="utf-8") as source,
        (AFTER / f"{split}.{kind}").open(encoding="ascii") as prompts,
    ):
        for prompt in prompts:
            a = numbers(prompt)
            row, cut, w, h = a[:4]
            while current < row:
                current += 1
                line = (
                    *tuple(
                        vocab.setdefault(x, len(vocab))
                        for x in next(source).casefold().split()
                    ),
                    0,
                )
            end = cut + w + h
            yield Site(row, cut, w, a[10:] == line[:end], line[end : end + 6])


def ballot(site: Site, d: Row, literal: Row, evidence: Row) -> dict[str, Choice]:
    """Recreate the fallback rules, inheriting the tie of the ballot actually used."""
    if (int(d["row"]), int(d["cut"])) != (site.row, site.cut):
        raise ValueError("Wrong query")
    answers = {}
    for pool in POOLS:
        for name in (pool, pool + "_col"):
            reply = numbers(d[name])
            answers[name] = Choice(reply, bool(numbers(d[name + "_vote"])[1]))
    suffix = Choice(numbers(literal["whole"]), int(evidence["whole_ties"]) > 1)
    col = Choice(
        numbers(literal["column"]), any(i > 1 for i in numbers(evidence["column_ties"]))
    )
    answers["prior"] = answers["voters"] if answers["voters"].reply else suffix
    for key, pool in (("again", "renew"), ("keep", "same"), ("length", "mask")):
        answers[key] = answers[pool] if answers[pool].reply else answers["prior"]
    answers["next"] = next(
        (answers[k] for k in ("same_col", "voters_col") if answers[k].reply), col
    )
    answers["direct"] = suffix if int(literal["width"]) > site.w else answers["again"]
    return answers


@dataclass
class Score:
    """Count changed predictions, regardless of reaching the right X."""

    given: int = 0
    different: int = 0
    one: int = 0
    six: int = 0
    tied: int = 0

    def add(self, t: Site, x: Choice, ordinary: Choice) -> None:
        """Require an entirely correct prefix for credit."""
        self.given += bool(x.reply)
        self.different += x.reply != ordinary.reply
        self.one += t.reached and bool(t.answer) and t.answer[:1] == x.reply[:1]
        self.six += t.reached and t.six and t.answer == x.reply
        self.tied += x.tied


@dataclass
class Pair:
    """Count paired differences on the six-token panel."""

    n: int = 0
    wins: int = 0
    losses: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, t: Site, before: Choice, after: Choice) -> None:
        """Record only the net difference on each article."""
        self.n += 1
        if t.reached and before.reply != after.reply:
            gain = t.answer == after.reply
            loss = t.answer == before.reply
            self.wins += gain
            self.losses += loss
            self.pages[t.row] += int(gain) - int(loss)

    def counts(self) -> tuple[int, ...]:
        """Separate positive and negative page-level changes."""
        return (
            self.n,
            self.wins,
            self.losses,
            sum(x > 0 for x in self.pages.values()),
            sum(x < 0 for x in self.pages.values()),
        )


@dataclass
class Panel:
    """One tie or page policy applied to all requests."""

    n: int = 0
    six: int = 0
    reached: int = 0
    right: int = 0
    scores: dict[str, Score] = field(default_factory=lambda: defaultdict(Score))
    pairs: dict[str, Pair] = field(default_factory=lambda: defaultdict(Pair))

    def add(self, t: Site, p: dict[str, Choice], ordinary: dict[str, Choice]) -> None:
        """Use shared opportunities within each comparison."""
        self.n += 1
        self.six += t.six
        self.reached += t.reached
        self.right += t.reached and t.six
        for key, x in p.items():
            self.scores[key].add(t, x, ordinary[key])
        if t.six:
            for pre, post in CONTRASTS:
                a, b = p[pre], p[post]
                if pre == "first" and not a.reply:
                    continue
                name = pre + "->" + post
                self.pairs[name].add(t, a, b)
                if a.reply and b.reply and not (a.tied or b.tied):
                    self.pairs[name + "_untied"].add(t, a, b)

    def show(self, kind: str, policy: str) -> None:
        """Skip methods without any possible witness."""
        print(kind, policy, self.n, self.six, self.reached, self.right)
        for key, s in self.scores.items():
            if s.given:
                print(key, s.given, s.tied, s.different, s.one, s.six)
        for pair, j in sorted(self.pairs.items()):
            print(pair, *j.counts())


def run(split: str) -> None:
    """Check every ordinary and changed prediction under both prompt sources."""
    with (PUBLIC / "index" / "words").open(encoding="utf-8") as words:
        vocab = {w.removesuffix("\n"): i for i, w in enumerate(words)}
    suffix = zip(
        table(split, "suffix.tsv", original=True),
        table(split, "suffix.evidence", original=True),
        strict=True,
    )
    print("group policy all six reached reached6")
    print("writer issued tied changed one correct6")
    print("contrast available6 gains losses pages+ pages-")
    for group, kind in enumerate(("observed", "generated")):
        panels = [Panel() for _ in POLICIES]
        variants = [table(split, kind + "." + k) for k in POLICIES]
        for i, (t, rows) in enumerate(
            zip(sites(split, kind, vocab), zip(*variants, strict=True), strict=True)
        ):
            literal, evidence = next(suffix)
            if any(int(e["row"]) != 2 * i + group for e in (literal, evidence)):
                raise ValueError("Wrong literal source")
            choices = [ballot(t, d, literal, evidence) for d in rows]
            for panel, p in zip(panels, choices, strict=True):
                panel.add(t, p, choices[0])
        for panel, name in zip(panels, ("all", *POLICIES[1:]), strict=True):
            panel.show(kind, name)
    if next(suffix, None):
        raise ValueError("Unexpected extra row")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
