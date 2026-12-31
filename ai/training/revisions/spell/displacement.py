"""Score a potential move of a word boundary, including its unchanged neighbors."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.revisions.spell.metrics import Scores
from ai.training.revisions.spell.seams import JOIN, SPLIT
from ai.training.revisions.spell.spelling import change, family, visible

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.spell.catalog import Table
    from ai.training.revisions.spell.panels import Cut
    from ai.training.revisions.spell.seams import Replies

SHARED = (
    ("joint", "support"),
    ("joint", "letters"),
    ("joint", "mirror"),
    ("joint", "frequency"),
    ("inverse", "inverse_support"),
    ("joint", "inverse"),
)
SPLITS = (
    *SHARED,
    ("both", "reflected"),
    ("run", "vote"),
    ("run", "once"),
    ("once", "mark"),
    ("once", "vote"),
    ("run", "mark"),
    ("shape", "mark"),
    ("shape", "length"),
    ("shape", "edge"),
    ("mixed", "run"),
    ("read", "run"),
    ("run", "unpack"),
    ("run", "literal"),
    ("apply", "literal"),
    ("apply", "run"),
)
JOINS = (
    *SHARED,
    ("joint", "attach"),
    ("apply", "common"),
    ("apply", "mark"),
    ("apply", "from_split"),
    ("from_split", "common"),
)


def reconstructed(q: Cut) -> bool:
    """Check whether deleting only boundaries reconstructs the earlier Mass."""
    x = q.row.old[q.i]
    written = q.body[0]
    for w in q.ref:
        written += w
        if written == x:
            return True
        if not x.startswith(written):
            return False
    return False


def answers(q: Cut, *, split: bool) -> Replies:
    """Use sealed replies as written and validate the supplied letters and position."""
    x, p = q.row.old[q.i], q.body[0]
    answers = q.body[4:]
    keys = SPLIT if split else JOIN
    replies = {k: tuple(v.split(" ")) for k, v in zip(keys, answers, strict=True)}
    if any(len(r) > 6 or "" in r[:-1] for r in replies.values()):
        raise ValueError("Invalid continuation")
    if split:
        q.require(q.i, q.j - 1)
        if not (p == q.row.new[q.j - 1] and x.startswith(p) and x != p):
            raise ValueError("Invalid visible space")
        replies["copy"] = q.row.copy(q.j)
    else:
        q.require(q.i, q.j)
        if (
            p != visible(x, q.row.new[q.j])
            or len(p) != len(x) + 1
            or any(not r[0].startswith(p) for r in replies.values())
        ):
            raise ValueError("Invalid first letter after an old word")
    return replies


class Displacement:
    """Keep all eligible positions and describe the verified moves separately."""

    def __init__(self, exact: Table, vocab: Table, *, split: bool) -> None:
        """Keep the simpler aligned suffix or prefix frequency as a comparison."""
        self.exact = exact
        self.vocab = vocab
        self.split = split
        self.stats = Scores("skip", SPLITS) if split else Scores("popular", JOINS)
        self.seen: set[tuple[str, str]] = set()

    def verification(self, q: Cut) -> Iterator[str]:
        """Only here require that the next two Masses actually agree."""
        i, j = q.i, q.j - int(self.split)
        a, b = q.row.old, q.row.new
        w, v = (1, 2) if self.split else (2, 1)
        if i + w + 2 > len(a) or j + v + 2 > len(b):
            return
        if a[i + w : i + w + 2] != b[j + v : j + v + 2]:
            return
        x, y = " ".join(a[i : i + w]), " ".join(b[j : j + v])
        if change(x, y):
            yield "verified"
            yield family(x, y)
            if not self.exact.frequency(x + "\t" + y):
                yield "verified_fresh"
                if self.exact.frequency(y + "\t" + x):
                    yield "reverse_only"
                else:
                    yield "neither_direction"

    def views(self, q: Cut, replies: Replies) -> Iterator[str]:
        """Compare generalization and non-letter positions independently."""
        x = q.row.old[q.i]
        p, exact, f, b = q.body[:4]
        here = x[len(p)] if self.split else p[-1]
        yield "letter" if here.isalpha() else "separator"
        yield "known" if int(exact) else "unrecorded"
        if int(f):
            yield "forward"
        if int(b):
            yield "inverse_available"
        if int(f) > 1:
            yield "competing"
        if (x, p) not in self.seen:
            self.seen.add((x, p))
            yield "first_old_prefix"
        if self.vocab.both(x) == (0, 0):
            yield "novel_old"
        if q.ref[0] and self.vocab.both(q.ref[0]) == (0, 0):
            yield "novel_target"
        if self.split:
            if replies["run"] != replies["vote"]:
                yield "feedback"
            yield "reconstructed" if reconstructed(q) else "changed_characters"
            if x[len(p) :].startswith(q.ref[0]) and q.ref[0]:
                yield "piece"
        elif len(q.ref[0]) > len(p):
            yield "hidden"
        yield from self.verification(q)

    def score(self, q: Cut, tags: list[str]) -> Replies:
        """Return the same replies for unconditional scoring on all cuts."""
        replies = answers(q, split=self.split)
        self.stats.add(q.row.page, q.ref, replies, [*tags, *self.views(q, replies)])
        return replies
