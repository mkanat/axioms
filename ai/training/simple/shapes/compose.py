"""Apply two independent changes in either order after finding the transported origin."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.echo import Anchor, Repetition
from ai.training.simple.shapes.family import Author, Family, popular, training
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import Matrix
from ai.training.simple.shapes.rows import ARTICLES, SIMPLE, TASKS, WORK
from ai.training.simple.shapes.write import inputs

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.shapes.rows import Words

NAME = "composition"
ORDERS = ("early", "late", "early_signed", "late_signed", "fixed", "unmoved")
PAIRS = ("repeat", "relocate", "transfer", "ordinal")
NEXT = (
    "transported",
    "first",
    "second",
    "absolute",
    "last",
    "opposite",
    "first_common",
)
ROLES = (*ORDERS, *PAIRS, *NEXT)

type Proposals = dict[str, Words | None]


class Transport:
    """Transfer the origin when the material between A and C moves elsewhere."""

    def __init__(self, repeat: Repetition, f: Family) -> None:
        """Preserve a signed offset to the beginning of the material after A."""
        self.repeat = repeat
        self.family = f
        self.scope = repeat.scope
        self.old = self.scope.anchor
        if not f.c or f.left[0] != self.old.mass or self.old.delta >= 0:
            raise ValueError("No shared edge with a preceding occupant")
        self.new = Anchor(f.c[0], self.old.delta)
        self.shorten = {len(f.left) + b + len(f.right) for b in f.b.lengths}
        removed = {word for group in f.b.fixed.values() for word in group.values()}
        self.invariant = self.scope.always.difference(
            f.left, f.right, removed, {self.new.mass}
        )
        self.form = self.scope.form

    def position(self, text: Words) -> int | None:
        """Find a candidate occupant on new material without the old origin."""
        if self.old.mass in text:
            return None
        j = self.new.locate(text)
        if j is None:
            return None
        a = j - self.new.delta
        if (
            not self.family.a.accepts(text[:a])
            or text[a : a + len(self.family.c)] != self.family.c
            or not self.repeat.valid(text[j])
        ):
            return None
        return j

    def allowed(self, prior: Words, later: Words) -> bool:
        """Shorten the possible distances and retain invariant positions outside B."""
        if len(later) < 2:
            return False
        i = self.position(prior)
        if i is None:
            return False
        middle = prior[i - self.new.delta + 1 :]
        return (
            len(middle) >= 1
            and self.invariant.issubset(middle)
            and self.scope.pool.accepts(prior[-1], later[0])
            and any(
                self.scope.short <= len(middle) + change <= self.scope.long
                for change in self.shorten
            )
        )

    def split(self, text: Words, *, fixed: bool = False) -> Words | None:
        """Repeat from the transported anchor or from the old fixed ordinal."""
        j = self.position(text)
        if j is None:
            return None
        shell = self.form.shell
        for i in self.form.movable(text):
            stop = i + len(shell.old)
            if self.allowed(text[:i], text[stop:]):
                index = self.form.earlier.index if fixed else j
                if index >= i:
                    return None
                return shell.propose(Move(i, stop, ()), text[index]).apply(text)
        return None

    def join(self, text: Words, *, fixed: bool = False) -> Words | None:
        """Recognize a repetition from the new origin when no old origin is present."""
        i = text.index(self.family.end)
        prior = text[:i]
        j = self.position(prior)
        if j is None:
            return None
        shell = self.form.shell
        index = self.form.earlier.index if fixed else j
        if index >= i:
            return None
        after = (*shell.left, text[index], *shell.right)
        stop = i + len(after)
        if text[i:stop] != after or not self.allowed(prior, text[stop:]):
            return None
        return Move(i, stop, shell.old).apply(text)

    def word(self, text: Words) -> Proposals:
        """Predict the learned occupant on independent input without the original mark."""
        j = self.position(text)
        if j is None:
            return {}
        roles = {
            "first": 0,
            "second": 1,
            "absolute": self.form.earlier.index,
            "last": len(text) - 1,
            "transported": j,
            "opposite": j - 2 * self.new.delta,
            "first_common": next(
                (i - 1 for i, w in enumerate(text) if i and w in self.repeat.frequent),
                len(text),
            ),
        }
        return {
            role: (text[k],) if k < len(text) else None for role, k in roles.items()
        }


def normalized(answer: Words | None, end: str) -> tuple[Words, Words]:
    """Require a single internal boundary for the input to the next operation."""
    if answer is None or answer.count(end) != 1:
        raise ValueError("Expected an ordered pair")
    i = answer.index(end)
    return answer[:i], answer[i + 1 :]


def merge(pair: Words | None, last: Words, end: str) -> Words | None:
    """Attach the last unit after operating on the earlier one."""
    return None if pair is None else (*pair, end, *last)


class Chain:
    """Ask how a newly built unit can participate in a further observation."""

    def __init__(self, echo: Repetition, mover: Author) -> None:
        """Keep the two sets of observations and the earlier positions separate."""
        self.echo = echo
        self.mover = mover
        self.f = mover.family
        self.end = self.f.end
        self.relative = Transport(echo, self.f)

    def repeated(self, text: Words, *, split: bool) -> Words | None:
        """Require the earlier anchor and the two pooled neighboring positions."""
        answers = self.echo.split(text) if split else self.echo.join(text)
        m = answers.get("copied")
        if m is None or "shared" not in self.echo.scope.limits(text, m, split=split):
            return None
        return m.apply(text)

    def moved(self, text: Words, *, signed: bool) -> Words | None:
        """Repeat the earlier occupant or select an independent opening word."""
        policy = "signed" if signed else "copy_last"
        m = self.mover.split(text).get(policy)
        return None if m is None else m.apply(text)

    def split(self, text: Words) -> Proposals:
        """Apply the repetition early or late, always to the current first unit."""
        out: Proposals = dict.fromkeys(ROLES)
        out.update(self.relative.word(text))
        out["transfer"] = self.relative.split(text)
        out["ordinal"] = self.relative.split(text, fixed=True)
        earlier = self.repeated(text, split=True)
        moved = self.moved(text, signed=False)
        out.update(repeat=earlier, relocate=moved)
        if earlier:
            first, last = normalized(earlier, self.end)
            out["early"] = merge(self.moved(first, signed=False), last, self.end)
            out["early_signed"] = merge(self.moved(first, signed=True), last, self.end)
        if moved:
            first, last = normalized(moved, self.end)
            next_pair = self.relative.split(first)
            out["late"] = merge(next_pair, last, self.end)
            out["fixed"] = merge(self.relative.split(first, fixed=True), last, self.end)
            out["unmoved"] = merge(self.repeated(first, split=True), last, self.end)
            _, suffix = normalized(self.moved(text, signed=True), self.end)
            out["late_signed"] = merge(next_pair, suffix, self.end)
        return out

    def join(self, text: Words) -> Proposals:
        """Check inverse opportunities on genuinely supplied two-unit openings."""
        out: Proposals = dict.fromkeys(ROLES)
        out["repeat"] = self.repeated(text, split=False)
        out["relocate"] = self.f.join(text)
        out["transfer"] = self.relative.join(text)
        return out

    def recover(
        self, output: Words, *, early: bool, fixed: bool = False
    ) -> Words | None:
        """Reconstruct a single unit from the three units alone, without stored cuts."""
        i = len(output) - 1 - output[::-1].index(self.end)
        first, last = normalized(output[:i], self.end)
        pair = (*first, self.end, *last)
        back = self.f.join(pair) if early else self.relative.join(pair, fixed=fixed)
        if back is None:
            return None
        remaining = (*back, *output[i:])
        if early:
            return self.repeated(remaining, split=False)
        return self.f.join(remaining)

    def blind(self, output: Words, *, fixed: bool = False) -> set[Words]:
        """Attempt both orders and keep every distinct reconstruction."""
        recovered = {
            self.recover(output, early=early, fixed=fixed) for early in (True, False)
        }
        return {x for x in recovered if x is not None}

    def publish(self, part: str, task: str, path: Path) -> str:
        """Serialize variable-length proposals, omitting only the shared final mark."""
        with path.open("w", encoding="utf-8") as out:
            print("page", "text", *ROLES, sep="\t", file=out)
            for query in inputs(part, task, self.end):
                answers = (
                    self.split(query.text)
                    if task.startswith("split")
                    else self.join(query.text)
                )
                print(
                    query.key,
                    " ".join(query.text),
                    *(" ".join(answers[k] or ()) for k in ROLES),
                    sep="\t",
                    file=out,
                )
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    def run(self, part: str) -> None:
        """Publish decisions before unsealing the independent account."""
        folder = WORK / part / NAME
        folder.mkdir(parents=True, exist_ok=True)
        lines = []
        for task in TASKS[:2] if part == "prompts" else TASKS:
            path = folder / f"{task}.answers.tsv"
            code = self.publish(part, task, path)
            lines.append(f"{code}  {path}")
            print(lines[-1], flush=True)
        (folder / "outputs.sha256").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )


def chain() -> Chain:
    """Discover both reusable operations without consulting any new subject."""
    data = load()
    f = Family(popular(training(WORK, SIMPLE, data.end)), data.end)
    return Chain(Repetition(data), Author(f, Matrix(data, additional=True)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    author = chain()
    for name in args.part:
        author.run(name)
