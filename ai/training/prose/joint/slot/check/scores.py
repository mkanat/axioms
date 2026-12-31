"""Check both pilot score tables with source rows, our ballots and filed controls."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.slot.check.pilot import (
    ANSWER,
    JOINT,
    ROW,
    WORK,
    WRITER,
    continuation,
    read,
)
from ai.training.prose.joint.slot.check.replay import (
    RULES,
    Book,
    Opening,
    Result,
    Vote,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.slot.check.replay import Sequence

type Panel = tuple[int, str, str, str]
type Comparison = tuple[str, str, Sequence]


def seen(book: Book, block: Sequence) -> bool:
    """Choose a rarest spelling and check every occurrence in full."""
    i = min(range(len(block)), key=lambda j: book.count(block[j]))
    return any(
        p >= i and book.text[p - i : p - i + len(block)] == block
        for p in book.posts.get(block[i], [])
    )


def clear(book: Book, paragraph: Sequence) -> bool:
    """Look for complete short paragraphs or any shared 32-position run."""
    width = min(32, len(paragraph))
    return not any(
        seen(book, paragraph[k : k + width]) for k in range(len(paragraph) - width + 1)
    )


def records() -> dict[int, Result]:
    """Read the auditor's local predictions with no author text."""
    out: dict[int, Result] = {}
    for row in ROW.iter_unpack((WORK / "observations").read_bytes()):
        opening = Opening(*row[:7])
        votes = {k: Vote(*row[7 + i * 4 : 11 + i * 4]) for i, k in enumerate(RULES)}
        out[row[0]] = Result(opening, votes, (row[51], row[52]), (row[53], row[54]))
    return out


@dataclass
class Counts:
    """Keep individual gains and losses even where the article ends even."""

    n: int = 0
    changes: int = 0
    before: int = 0
    after: int = 0
    gain: int = 0
    loss: int = 0
    signs: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, goal: Sequence, new: Sequence, old: Sequence) -> None:
        """Accumulate paired exact choices for the current horizon."""
        a = old[: len(goal)] == goal
        b = new[: len(goal)] == goal
        self.n += 1
        self.changes += old[: len(goal)] != new[: len(goal)]
        self.before += a
        self.after += b
        self.gain += b and not a
        self.loss += a and not b
        self.signs[page] += b - a

    def record(self) -> Sequence:
        """Summarize the counts and the article-level extrema including zero."""
        signs = self.signs.values()
        return (
            self.n,
            len(signs),
            self.changes,
            self.before,
            self.after,
            self.gain,
            self.loss,
            sum(x > 0 for x in signs),
            sum(x < 0 for x in signs),
            max(0, *signs),
            min(0, *signs),
        )


class Trial(NamedTuple):
    """Keep the author and screen calculations outside the decision process."""

    book: Book
    letters: frozenset[int]
    result: Result
    truth: Sequence
    known: bool
    novel: bool
    clear: bool
    controls: dict[str, Sequence]

    def groups(self, rule: str, issue: Sequence) -> Iterator[str]:
        """Distinguish new placements from new following runs."""
        vote = self.result.votes[rule]
        flags = (self.result.direct if rule == "exact" else self.result.other)[1]
        q = self.result.query
        lexical = {q.x, q.y, q.z, vote.mass} <= self.letters
        groups = {
            "clear": self.clear,
            "repeated": vote.votes >= 2,
            "pages": bool(flags & 1),
            "middles": bool(flags & 2),
            "new_distance": not flags & 4,
            "new_xqf": not flags & 8,
            "new_xq": not self.known,
            "author_new_six": self.novel,
            "letters": lexical,
            "letters_with_author": lexical and self.truth[0] in self.letters,
        }
        if len(self.truth) == 1:
            groups["allow_keeps_z"] = self.result.votes["allow"].mass == q.z
            groups["majority"] = vote.votes >= 2 and vote.votes > vote.size // 2
        elif 0 not in issue and not seen(self.book, issue):
            groups["proposed_new_six"] = True
            groups["both_new_six"] = self.novel
        yield from (k for k, enabled in groups.items() if enabled)

    def comparisons(
        self, rule: str, issue: Sequence, *, first: bool
    ) -> Iterator[Comparison]:
        """Emit just the donor comparison for secondary controls."""
        q = self.result.query
        donor = continuation(self.book, q.donor + 1)
        yield "issued", "donor", donor
        if rule not in {"exact", "other"}:
            return
        for name, baseline in self.controls.items():
            yield "issued", name, baseline
        sets = list(self.groups(rule, issue))
        if first:
            sets.append("first")
        for s in sets:
            yield s, "donor", donor
            yield s, "combined", self.controls["combined"]
        if len(self.truth) == 1:
            for k, v in self.result.votes.items():
                if v.size and k != rule:
                    yield "both", k, (v.mass,)
        else:
            d = q.d if rule == "exact" else q.alternative
            start = self.result.votes[rule].origin + d
            yield "issued", "x_tail", continuation(self.book, start)


def controls(tag: str) -> dict[int, Sequence]:
    """Use the supplied pilot joint ledger over the pilot One choice."""
    return {
        row[0]: row[1:]
        for row in ANSWER.iter_unpack((JOINT / "pilot" / f"dev.{tag}").read_bytes())
    }


class Report:
    """Recount every opening and each applicable pairing in the pilot."""

    def __init__(self) -> None:
        """Read source text first and take the literal and joint answers as filed."""
        words = {"": 0}
        self.book = Book(read("train", words))
        self.dev = list(read("dev", words))
        self.letters = frozenset(i for w, i in words.items() if w.isalpha())
        self.totals: Counter[tuple[int, str]] = Counter()
        self.panels: dict[Panel, Counts] = defaultdict(Counts)
        self.issued: set[tuple[int, str]] = set()
        self.joint = {1: controls("next"), 6: controls("six")}
        data = (JOINT.parent / "pilot/prose/literal/dev.one").read_bytes()
        self.one = list(Struct("<8I").iter_unpack(data))

    def baseline(self, i: int, target: Sequence) -> dict[str, Sequence]:
        """Use empty strong overrides in the pilot and count immediate End."""
        h = len(target)
        p = self.one[i][5 if h == 1 else 3]
        answer = continuation(self.book, p + 1) if p else (-1,) * 6
        out = {
            "one": answer,
            "strong": answer,
            "combined": self.joint[h].get(i, answer),
        }
        self.totals[(h, "n")] += 1
        for name, value in out.items():
            self.totals[(h, name)] += value[:h] == target
        return out

    def row(
        self, page: int, paragraph: Sequence, start: int, files: dict[int, Result]
    ) -> None:
        """Identify first replies before checking how much real text remains."""
        no_overlap = clear(self.book, paragraph)
        for end in range(1, len(paragraph) + 1):
            i = start + end - 1
            actual = paragraph[end : end + 6]
            first = actual[:1] or (0,)
            goals = (first, actual) if len(actual) == 6 else (first,)
            references = {len(a): self.baseline(i, a) for a in goals}
            if i not in files:
                continue
            result = files.pop(i)
            q = result.query
            known = seen(self.book, paragraph[end - q.d : end])
            if known != (self.one[i][0] >= q.d):
                raise ValueError("Different support for the original ending")
            novel = len(actual) == 6 and not seen(self.book, actual)
            tail = continuation(self.book, q.donor + 1)[1:]
            for rule, vote in result.votes.items():
                if not vote.size:
                    continue
                issue = (vote.mass, *tail)
                initial = (page, rule) not in self.issued
                self.issued.add((page, rule))
                for truth in goals:
                    h = len(truth)
                    trial = Trial(
                        self.book,
                        self.letters,
                        result,
                        truth,
                        known,
                        novel,
                        no_overlap,
                        references[h],
                    )
                    for scope, base, old in trial.comparisons(
                        rule, issue, first=initial
                    ):
                        self.panels[(h, rule, scope, base)].add(page, truth, issue, old)

    def run(self) -> None:
        """Verify both ordinal order and coverage before reading published totals."""
        files = records()
        start = 0
        for page, row in self.dev:
            self.row(page, row, start, files)
            start += len(row)
        if files or start != len(self.one):
            raise ValueError("Misaligned request numbers")
        self.check("pairs")
        self.check("all")

    def check(self, name: str) -> None:
        """Compare all rows and fields, handling either table layout."""
        expected: dict[tuple[str, ...], Sequence] = {}
        for (h, rule, scope, base), panel in self.panels.items():
            if name == "pairs":
                expected[(str(h), rule, scope, base)] = panel.record()
            elif (
                rule in {"exact", "other"}
                and scope == "issued"
                and base in {"one", "strong", "combined"}
            ):
                hit = self.totals[(h, base)]
                expected[(str(h), base, rule)] = (
                    *panel.record(),
                    self.totals[(h, "n")],
                    hit,
                    hit + panel.gain - panel.loss,
                )
        length = len(expected)
        width = 4 if name == "pairs" else 3
        lines = (WRITER / f"{name}.tsv").read_text(encoding="ascii").splitlines()
        for line in lines[1:]:
            columns = line.split("\t")
            key = tuple(columns[:width])
            saved = tuple(map(int, columns[width:]))
            rebuilt = expected.pop(key)
            if saved != rebuilt:
                raise ValueError((name, key, saved, rebuilt))
        if expected:
            raise ValueError((name, list(expected)))
        print(f"{name} matched {length} rows")


if __name__ == "__main__":
    Report().run()
