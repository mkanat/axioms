"""Revisit the next position after proposing an identity for the shorter form."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.align import shuffled
from ai.training.initials.expand.observe import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.initials.expand.align import Groups, Reading
    from ai.training.initials.expand.context import Example, Prompt
    from ai.training.initials.expand.observe import Form

type Counts = Counter[str]
type Totals = dict[str, Counts]


def contexts(left: Form) -> Iterator[Form]:
    """Take successively larger Collections of positions before the short form."""
    yield ()
    for i in range(1, 4):
        if i > len(left):
            yield ("", *left)
            break
        yield left[-i:]


def best(votes: Counts, default: str) -> str:
    """Break ties by folded spelling. End is the earliest one."""
    return min(votes, key=lambda w: (-votes[w], w), default=default)


class Two(NamedTuple):
    """First uses with or without explicit definitions."""

    raw: Counts
    ordinary: Counts


class Direct:
    """Record the first occurrence of each short spelling without expanding it."""

    def __init__(self, questions: Sequence[Prompt]) -> None:
        """Project the counts onto just the positions needed for the visible prefixes."""
        self.columns = {
            c: Two(Counter(), Counter())
            for q in questions
            for c in contexts(q.local(3))
        }

    def add(self, left: Form, right: str, *, marked: bool) -> None:
        """Count each further position together with its observed origins."""
        for c in contexts(left):
            cell = self.columns.get(c)
            if not cell:
                break
            cell.raw[right] += 1
            if not marked:
                cell.ordinary[right] += 1

    def votes(self, q: Prompt) -> Two:
        """Extend as long as one follower has at least two different page witnesses."""
        a, b = self.columns[()]
        for c in contexts(q.local(3)):
            if c:
                x, y = self.columns[c]
                if max(x.values(), default=0) >= 2:
                    a = x
                if max(y.values(), default=0) >= 2:
                    b = y
        return Two(a, b or a)


def observed(
    first: str, training: Groups, queries: dict[str, list[Prompt]]
) -> dict[str, Direct]:
    """Read first uses, separately marking those with an explicit adjacent label."""
    counted = {short: Direct(values) for short, values in queries.items()}
    paired = {
        short: {
            r.page
            for r in training.earlier[short]
            if r.kind in {"contract", "immediate"}
        }
        | training.conflicts[short]
        for short in counted
    }
    with (ROOT / "train.first" / (first + ".tsv")).open(encoding="utf-8") as stream:
        for line in stream:
            x, d, _, _, left, z = line.rstrip("\n").split("\t")
            if x in counted:
                prior = tuple(left.casefold().split())
                counted[x].add(prior, z.casefold(), marked=int(d) in paired[x])
    return counted


class Inherited:
    """Try applying the longer form's identity to its first later use."""

    def __init__(self, rows: Sequence[Example], first: Sequence[Example]) -> None:
        """Keep immediate followers, their reversed counterparts and displaced links."""
        self.all: Counts = Counter()
        self.by_name: Totals = defaultdict(Counter)
        self.before: Totals = defaultdict(Counter)
        self.rotated: Totals = defaultdict(Counter)
        self.direct: Totals = defaultdict(Counter)
        for r, off in zip(rows, shuffled(rows), strict=True):
            name = r.spelling.casefold()
            self.all[r.answer] += 1
            self.by_name[name][r.answer] += 1
            self.rotated[off][r.answer] += 1
            self.before[name][r.prompt.local(1)[0] if r.prompt.same else ""] += 1
        for r in first:
            if r.kind == "contract":
                self.direct[r.spelling.casefold()][r.answer] += 1


class Support(NamedTuple):
    """Select a next spelling and optionally require agreement in additional rows."""

    local: Counts
    plain: str

    def check(self, votes: Counts) -> str:
        """Keep the local permission unless there is contrary repeated evidence."""
        if votes[self.plain]:
            return self.plain
        return min(
            (w for w in self.local if votes[w] >= 2),
            key=lambda w: (-self.local[w], w),
            default=self.plain,
        )

    def tied(self, votes: Counts) -> str:
        """Change the earlier proposal only on an exact local count tie."""
        return min(
            (w for w in self.local if self.local[w] == self.local[self.plain]),
            key=lambda w: (-votes[w], w),
            default=self.plain,
        )


def propose(q: Prompt, r: Reading, direct: Direct, roles: Inherited) -> dict[str, str]:
    """Restrict the next position using an interpretation of the current one."""
    raw, prior = direct.votes(q)
    ordinary = best(prior, "")
    support = Support(prior, ordinary)
    common, chosen = r.choices["common"], r.choices["align"]
    group = roles.by_name[chosen]
    most = roles.by_name[common]
    return {
        "raw": best(raw, ""),
        "plain": ordinary,
        "after": best(roles.all, ordinary),
        "after_common": best(most, ordinary),
        "after_chosen": best(group, ordinary),
        "pool": support.check(roles.all),
        "frequent": support.check(most),
        "chosen": support.check(group),
        "mirror": support.check(roles.before[chosen]),
        "displace": support.check(roles.rotated[chosen]),
        "definitions": support.check(roles.direct[chosen]),
        "tie_pool": support.tied(roles.all),
        "tie_common": support.tied(most),
        "tie_chosen": support.tied(group),
    }
