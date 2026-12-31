"""Ask what follows a newly visible space, and what replaces an older space."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.answer import COMPARE, tally
from ai.training.revisions.spell.prefix import HORIZON, emit

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.spell.answer import Changes, Reader
    from ai.training.revisions.spell.columns import Seen
    from ai.training.revisions.spell.prefix import Cursor
    from ai.training.revisions.spell.spelling import Words

type Key = tuple[str, str, str]
type Replies = dict[str, Words]


def places(left: str, right: str) -> tuple[Key, ...]:
    """Locate the new space within an earlier spelling."""
    return (
        ("left", left[-1], ""),
        ("right", "", right[0]),
        ("both", left[-1], right[0]),
        ("next", right[0], right[1:2]),
        ("rest", "", right),
    )


def lengths(tail: str) -> tuple[Key, ...]:
    """Count the observed character and its distance to End separately and together."""
    n = str(len(tail))
    return (("extent", tail[0], n), ("edge", tail[0], ""), ("length", "", n))


def movement(tail: str, z: str, t: str) -> str:
    """Find which old interval begins the observed continuation, if any."""
    if t == z:
        return "skip"
    if t == tail:
        return "tail"
    if t == tail[1:] and t:
        return "drop"
    if t == tail[:1]:
        return "unpack"
    return ""


def learn(folder: Path) -> None:
    """After the supplied space, count all replies, including other changes and End."""
    votes: dict[Key, Counter[str]] = defaultdict(Counter)
    previous = ""
    offered: set[Key] = set()
    with (folder / "seams.tsv").open(encoding="utf-8") as rows:
        for row in rows:
            page, _, _, _, _, x, z, _, y, t = row.rstrip("\n").split("\t")
            if not (x.startswith(y) and x[0].isalpha()):
                continue
            if page != previous:
                previous = page
                offered.clear()
            tail = x[len(y) :]
            for names, answer in (
                (places(y, tail), t),
                (lengths(tail), movement(tail, z, t)),
            ):
                for k in names:
                    if k not in offered:
                        votes[k][answer] += 1
                        offered.add(k)
    with (folder / "spaces.tsv").open("w", encoding="utf-8") as out:
        for key, counts in sorted(votes.items()):
            t, n = counts.most_common(1)[0]
            if t and n >= 3 and 2 * n > counts.total():
                print(*key, t, n, counts.total(), sep="\t", file=out)


class WordsAfter:
    """Use only votes with a strict majority in the training pages."""

    def __init__(self, folder: Path) -> None:
        """Keep the training pages entirely separate from the prompts."""
        self.votes: dict[Key, str] = {}
        with (folder / "spaces.tsv").open(encoding="utf-8") as rows:
            for row in rows:
                k, a, b, t, _, _ = row.rstrip("\n").split("\t")
                self.votes[(k, a, b)] = t

    def propose(self, left: str, right: str) -> str:
        """Try positions measured from End, then two and one forward characters."""
        options = places(left, right)
        return next(
            (self.votes[key] for j in (4, 3, 1) if (key := options[j]) in self.votes),
            "",
        )

    def feedback(self, x: str, y: str) -> str:
        """If a predicted token occupies part of a remaining suffix, advance again."""
        draft: list[str] = []
        left = y
        while len(left) < len(x) and len(draft) < HORIZON:
            right = x[len(left) :]
            reply = self.propose(left, right)
            if not reply:
                if draft:
                    draft.append(right)
                break
            draft.append(reply)
            if not right.startswith(reply):
                break
            left += reply
        return " ".join(draft)

    def choose(self, tail: str, guesses: Replies) -> None:
        """Look for a movement supported by both position and Mass, then either."""
        actions = [self.votes.get(k, "") for k in lengths(tail)]
        for k, v in zip(("extent", "edge", "length"), actions, strict=True):
            guesses[k] = guesses[v or "skip"]
        use = next((k for k in actions if k), "skip")
        guesses["shape"] = guesses[use]
        guesses["mixed"] = guesses[use] if use != "skip" else guesses["run"]


class ChangeAtSpace(NamedTuple):
    """Return sequences of actual Masses. A final empty Mass means End."""

    shown: str
    direct: bool
    forward: int
    backward: int
    guesses: Replies

    def record(self, i: int, keys: tuple[str, ...]) -> list[str | int]:
        """Record replies independently of the prediction code and training tables."""
        return [
            i,
            self.shown,
            int(self.direct),
            self.forward,
            self.backward,
            *(" ".join(self.guesses[k]) for k in keys),
        ]


COLUMNS = (*COMPARE, "frequency", "inverse", "inverse_support")
SPLIT = (
    "skip",
    "tail",
    "drop",
    "unpack",
    "mark",
    "literal",
    "left",
    "right",
    "both",
    "next",
    "rest",
    "reflected",
    "vote",
    "once",
    "run",
    "edge",
    "length",
    "extent",
    "shape",
    "mixed",
    "read",
    "apply",
    *COLUMNS,
)
JOIN = (
    "popular",
    "stop",
    "append",
    "replace",
    "attach",
    "common",
    "mark",
    "from_split",
    "apply",
    *COLUMNS,
)


class Spaces:
    """Compare literal tails, signed placements and observations of the reverse move."""

    def __init__(self, reader: Reader) -> None:
        """Use the same tables at either end of a word."""
        self.reader = reader
        self.reverse = reader.rules.reverse_widths()
        self.prefix = WordsAfter(reader.folder)

    def _choose(self, found: list[Seen], *, split: bool) -> dict[str, str]:
        ranked = sorted(found, key=lambda t: t.y)
        out = {}
        for key in (*COMPARE, "frequency"):
            if key == "frequency":
                d = max(
                    ranked,
                    key=lambda t: self.reader.vocab.frequency(t.y.rpartition(" ")[2]),
                )
            else:
                d = max(ranked, key=lambda t, k=key: tally(t, k))
            out[key] = d.y.rpartition(" ")[2] if split else d.y
        return out

    def _rank(
        self, guesses: Replies, c: Cursor, p: str, *, split: bool
    ) -> tuple[int, int]:
        w = 1 if split else 2
        i, a = c.site.pos, c.old
        ordinary = [
            d
            for d in self.reader.rules.matches(a, i, p)
            if d.rule.old == w and d.rule.new == 3 - w
        ]
        inverse = [d for d in self.reverse.matches(a, i, p) if d.rule.old == w]
        base = guesses["skip" if split else "popular"]
        for name, rows in (("forward", ordinary), ("inverse", inverse)):
            earned = self._choose(rows, split=split) if rows else {}
            for key in (
                (*COMPARE, "frequency") if name == "forward" else ("joint", "support")
            ):
                method = (
                    key
                    if name == "forward"
                    else "inverse"
                    if key == "joint"
                    else "inverse_support"
                )
                guesses[method] = emit(a, i, w, earned[key]) if rows else base
        return len(ordinary), len(inverse)

    def split(self, c: Cursor, y: str) -> ChangeAtSpace | None:
        """After the user supplied a shorter token, predict the next token."""
        i, a = c.site.pos, c.old
        if not c.site.anchored or i >= len(a) or not y:
            return None
        if not y[0].isalpha() or len(a[i]) <= len(y) or not a[i].startswith(y):
            return None
        x = a[i]
        tail = x[len(y) :]
        p = y + " "
        literal, _ = self.reader.literal.best_for(x + "\t" + p)
        one = self.prefix.propose(y, tail)
        run = self.prefix.feedback(x, y)
        choices = {
            "skip": "",
            "tail": tail,
            "drop": tail[1:],
            "unpack": tail[:1] + " " + tail[1:],
            "literal": literal[len(p) :],
            "reflected": self.prefix.votes.get(("both", tail[0], y[-1]), ""),
            "vote": one,
            "once": one + " " + tail[len(one) :]
            if one and tail.startswith(one)
            else one,
            "run": run,
        }
        for key in places(y, tail):
            choices[key[0]] = self.prefix.votes.get(key, "")
        guesses = {k: emit(a, i, 1, word) for k, word in choices.items()}
        self.prefix.choose(tail, guesses)
        guesses["mark"] = guesses["skip" if tail[0].isalpha() else "unpack"]
        guesses["read"] = guesses["literal" if literal else "run"]
        forward, backward = self._rank(guesses, c, p, split=True)
        guesses["apply"] = (
            guesses["literal"]
            if literal
            else guesses["run"]
            if run
            else guesses["joint"]
        )
        return ChangeAtSpace(y, bool(literal), forward, backward, guesses)

    def join(self, c: Cursor, p: str, changes: Changes) -> ChangeAtSpace | None:
        """Observe the first non-space after an earlier complete word."""
        i, a = c.site.pos, c.old
        if len(p) != len(a[i]) + 1:
            return None
        guesses = {
            k: changes.methods[k].render(c) for k in ("popular", "stop", "common")
        }
        z = a[i + 1] if i + 1 < len(a) else ""
        guesses["append"] = emit(a, i, 2, p + z)
        guesses["replace"] = emit(a, i, 2, p + z[1:])
        guesses["attach"] = guesses["replace" if z.startswith(p[-1]) else "append"]
        forward, backward = self._rank(guesses, c, p, split=False)
        guesses["apply"] = guesses["common" if changes.direct else "joint"]
        guesses["from_split"] = guesses["common" if changes.direct else "inverse"]
        guesses["mark"] = guesses[
            "common" if changes.direct or p[-1].isalpha() else "attach"
        ]
        return ChangeAtSpace(p, bool(changes.direct), forward, backward, guesses)
