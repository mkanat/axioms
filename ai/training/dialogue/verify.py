"""Verify every reported Echo, Add, Switch and Checked activation from the input texts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

BASE = Path("tmp/symbols/dialogue")
# Zero-based columns in the run, paired with their evidence columns.
LINKS = (("echo", 6, 19), ("add", 7, 20), ("switch", 15, 21))
type Words = tuple[str, ...]
type Counts = dict[Words, Counter[str]]


class Case(NamedTuple):
    """Keep only the visible suffix and the claim to check."""

    row: int
    method: str
    prefix: Words
    x: str
    y: str
    evidence: tuple[int, ...]


def checked(row: int, source: str, text: str) -> Case:
    """Locate the two changed words on opposite sides of the shared interval."""
    _, _, _, _, join, shared, linked = map(int, source.split())
    words = text.split()
    if not (linked == 1 and 1 <= shared <= 5 and shared < join < len(words)):
        raise ValueError(f"Invalid Checked join on line {row}")
    context = tuple(words[join - shared - 1 : join])
    return Case(row, "checked", context, "", words[join], ())


def claims(split: str) -> Iterator[Case]:
    """Match each record to its prompt and check the reported word and novelty."""
    with (
        (BASE / f"{split}.prompts").open(encoding="utf-8") as prompts,
        (BASE / f"{split}.run").open(encoding="utf-8") as runs,
    ):
        for row, (prompt, run) in enumerate(zip(prompts, runs, strict=True), 1):
            fields = run.rstrip("\n").split("\t")
            i, cut, question, visible, _ = prompt.split("\t")
            if fields[:2] != [i, cut] or len(fields) != (
                36 if cut in {"0", "8"} else 22
            ):
                raise ValueError(f"Unmatched run on line {row}")
            for name, col, info in LINKS:
                word = fields[col].partition(" ")[0]
                if fields[info] == "-":
                    if word != fields[2].partition(" ")[0]:
                        raise ValueError(f"Missing {name} evidence on line {row}")
                    continue
                x, y, *numbers = fields[info].split()
                q, r = question.split(), visible.split()
                if len(r) != int(cut) or y != word or x not in q:
                    raise ValueError(f"Unmatched {name} evidence on line {row}")
                if (
                    x in r
                    or y in r
                    or (x == y) != (name == "echo")
                    or (x != y and y in q)
                ):
                    raise ValueError(f"Invalid {name} activation on line {row}")
                yield Case(
                    row, name, ("<start>", *r)[-6:], x, y, tuple(map(int, numbers))
                )
            if len(fields) == 36 and fields[34] != "-":
                yield checked(row, fields[34], fields[35])


def followers(rows: Iterable[str], contexts: set[Words]) -> Counts:
    """Count every occurrence with a follower, including overlaps and observed stops."""
    counts: Counts = {c: Counter() for c in contexts}
    widths: dict[str, set[int]] = defaultdict(set)
    for c in contexts:
        widths[c[-1]].add(len(c))
    for line in rows:
        words = ("<start>", *line.split())
        for i in range(1, len(words)):
            for width in widths.get(words[i - 1], ()):
                if width <= i and (c := words[i - width : i]) in counts:
                    counts[c][words[i]] += 1
    return counts


class Training:
    """Index question and reply row numbers only for words in reported links."""

    def __init__(self, cases: list[Case]):
        """Count ordered neighbor pairs within each question or reply."""
        forms = {w for c in cases if c.x for w in (c.x, c.y)}
        self.questions: dict[str, set[int]] = {w: set() for w in forms}
        self.answers: dict[str, set[int]] = {w: set() for w in forms}
        self.slots: dict[str, set[Words]] = {
            w: set() for c in cases if c.x and c.x != c.y for w in (c.x, c.y)
        }
        self.days: list[str] = []
        self.replies: list[str] = []
        with (BASE / "train.pairs").open(encoding="utf-8") as pairs:
            for i, line in enumerate(pairs):
                debate, q, r = line.rstrip("\n").split("\t")
                self.days.append(debate[:10])
                self.replies.append(r)
                for text, index in ((q, self.questions), (r, self.answers)):
                    words = text.split()
                    for w in forms.intersection(words):
                        index[w].add(i)
                    for j in range(1, len(words) - 1):
                        w = words[j]
                        if w in self.slots and words[j + 1] != "<end>":
                            self.slots[w].add((words[j - 1], words[j + 1]))

    def relation(self, case: Case, c: Words) -> tuple[int, int, int, int, int]:
        """Recount joint rows once each, even when a placement repeats."""
        x, y = case.x, case.y
        n = len(self.days)
        q, r = self.questions[x], self.answers[y]
        witnesses = q & r
        shared = 0
        if x != y:
            witnesses -= self.questions[y]
            shared = len(self.slots[x] & self.slots[y])
        days = len({self.days[i] for i in witnesses})
        phrase = " " + " ".join((*c, y)) + " "
        joint = sum(phrase in f" <start> {self.replies[i]} " for i in witnesses)
        if not (5 <= len(q) <= n // 10 and 5 <= len(r) <= n // 10):
            raise ValueError(f"Invalid word frequency on line {case.row}")
        ratio = n * len(witnesses) // (len(q) * len(r))
        if len(witnesses) < 5 or days < 4 or ratio < 10:
            raise ValueError(f"Ineligible link on line {case.row}")
        return len(witnesses), days, ratio, shared, joint

    def verify(
        self, case: Case, c: Words, direct: Counter[str], other: Counter[str]
    ) -> None:
        """Check each method's threshold and all eight reported counts."""
        d, e = direct[case.y], other[case.y]
        good_d = d > 0 and 4 * d >= max(direct.values())
        good_e = e > 0 and 4 * e >= max(other.values())
        if case.method == "checked":
            if d + e < 2 or not (good_d or good_e):
                raise ValueError(f"Unsupported Checked join on line {case.row}")
            return
        count, days, ratio, shared, joint = self.relation(case, c)
        actual = (count, days, ratio, shared, len(c), d, e, joint)
        if case.evidence != actual:
            raise ValueError(f"{case} disagrees with {actual}")
        if not good_e or (case.method == "add" and not good_d):
            raise ValueError(f"Failed quarter rule on line {case.row}")
        if case.method == "switch" and (not shared or d or not direct[case.x]):
            raise ValueError(f"Ineligible Switch on line {case.row}")


def verify(split: str) -> None:
    """Derive context lengths from replies before opening the other turns."""
    cases = list(claims(split))
    training = Training(cases)
    suffixes = {c.prefix[j:] for c in cases for j in range(len(c.prefix))}
    direct = followers(training.replies, suffixes)
    repeated = {s for s, counts in direct.items() if counts.total() >= 2}
    selected: list[Words] = []
    for case in cases:
        p = case.prefix
        c = next((p[j:] for j in range(len(p)) if p[j:] in repeated), ())
        # Empty contexts have no other-turn counts, so no activation can use one.
        if not c or (case.method == "checked" and c != p):
            raise ValueError(f"Missing repeated context on line {case.row}")
        selected.append(c)
    with (BASE / "train.other").open(encoding="utf-8") as turns:
        other = followers(
            (line.rstrip("\n") + " <end>" for line in turns), set(selected)
        )
    for case, c in zip(cases, selected, strict=True):
        training.verify(case, c, direct[c], other[c])
    print(split, "verified", Counter(case.method for case in cases))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    verify(parser.parse_args().split)
