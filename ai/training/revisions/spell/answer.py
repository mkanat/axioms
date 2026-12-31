"""Complete an old passage from the prefix of its newer version."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.catalog import Table
from ai.training.revisions.spell.columns import Catalog
from ai.training.revisions.spell.echo import Echo, order, proposals
from ai.training.revisions.spell.hidden import MASKS, Masks
from ai.training.revisions.spell.initials import (
    WITHIN,
    Initials,
    reciprocal,
    relations,
    strongest,
)
from ai.training.revisions.spell.prefix import emit
from ai.training.revisions.spell.spelling import visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.spell.columns import Seen
    from ai.training.revisions.spell.prefix import Cursor, Motion
    from ai.training.revisions.spell.spelling import Words


class Replacement(NamedTuple):
    """Take this many old words out, then put these Masses at their position."""

    take: int
    write: str

    def render(self, c: Cursor) -> Words:
        """Include a continuation through six positions or the first End."""
        return emit(c.old, c.site.pos, self.take, self.write)


class Transfer(NamedTuple):
    """Answers compared at the same word boundary."""

    motion: Motion
    offer: Replacement
    methods: dict[str, bool]


class Changes(NamedTuple):
    """Choices after the first letter that rules out the older spelling."""

    direct: Replacement | None
    observed: list[Seen]
    earlier: Motion | None
    methods: dict[str, Replacement]


def request(c: Cursor, word: str) -> str:
    """Observe only up to the first differing character at a suitable opening."""
    s = c.site
    if not s.anchored or s.pos == len(c.old):
        return ""
    x = c.old[s.pos]
    if not word or not word[0].isalpha() or not x[0].isalpha():
        return ""
    return visible(x, word)


def earlier(c: Cursor, partial: str = "") -> Motion | None:
    """Use a previous change only if it agrees with the supplied letters."""
    return max(
        (m for m in c.moves() if m.y.startswith(partial)), key=order, default=None
    )


def score(readings: tuple[int, ...]) -> tuple[int, int]:
    """Prefer more occupied positions, breaking ties by total supporting pages."""
    return sum(v > 0 for v in readings), sum(readings)


def tally(d: Seen, criterion: str) -> tuple[int, int, int]:
    """Compare the same movements by different selections of columns."""
    if criterion == "support":
        return d.pages, 0, 0
    if criterion == "letters":
        values = d.letters
    elif criterion == "words":
        values = d.neighbors
    elif criterion == "joint":
        values = (*d.letters, *d.neighbors)
    elif criterion == "mirror":
        values = (*d.letters, *d.reversed_neighbors)
    else:
        raise ValueError(criterion)
    return (*score(values), d.pages)


COMPARE = ("support", "letters", "words", "joint", "mirror")
METHODS = (
    "graft",
    "stop",
    "shift",
    "popular",
    "whole",
    "only",
    "frequency",
    *COMPARE,
    "earlier",
    "common",
    "framed",
    "reversed",
    "project",
    "shared",
    "both",
    "forward",
    "counterpart",
    "long",
    "applied",
    "edge_start",
    "edge_middle",
    "edge_end",
    "edge_turn",
    "edge_selected",
    "edge_known",
    *WITHIN,
    *("mask_" + k for k in MASKS),
)


class Frames:
    """Try the same word with preceding and following Masses as additional origins."""

    def __init__(self, folder: Path) -> None:
        """Read the columns for complete intervals with or without each neighbor."""
        self.tables = {k: Table(folder, k) for k in ("XL", "XR", "XLR", "L", "R", "LR")}

    def pick(
        self, c: Cursor, p: str, *, known: bool, reversed_words: bool
    ) -> Replacement | None:
        """Rank whole witnesses by number of matching signs then by distinct pages."""
        best = (0, 0)
        winner = None
        i = c.site.pos
        for w in (1, 2) if known else (1,):
            if i + w > len(c.old):
                continue
            left = c.old[i - 1] if i else ""
            right = c.old[i + w] if i + w < len(c.old) else ""
            if reversed_words:
                left, right = right, left
            head = " ".join(c.old[i : i + w]) + "\t" if known else ""
            for name, key in (("LR", left + "\t" + right), ("L", left), ("R", right)):
                if len(name) < best[0]:
                    break
                table = self.tables["X" + name if known else name]
                y, n = table.best_for(head + key + "\t" + p)
                if n and (len(name), n) > best:
                    best = (len(name), n)
                    winner = Replacement(w, y)
        return winner


class Reader:
    """Propose continuations from training records and already supplied Masses."""

    def __init__(self, folder: Path) -> None:
        """No held-out file is opened or required."""
        self.folder = folder
        self.vocab = Table(folder, "counts")
        self.literal = Table(folder, "literal")
        self.frames = Frames(folder)
        self.rules = Catalog(folder)
        self.echo = Echo(folder)
        self.initials = Initials(folder)
        self.locations = {
            label: reciprocal(strongest(counts))
            for label, counts in relations(folder).items()
        }
        self.masks = Masks(folder)

    def boundary(self, c: Cursor) -> Transfer | None:
        """Make a proposal with no characters of the new answer supplied."""
        m = earlier(c)
        if m is None:
            return None
        chosen = proposals(m, self.echo, self.vocab, self.literal)
        return Transfer(m, Replacement(m.prior.rule.old, m.y), chosen)

    def direct(self, c: Cursor, partial: str) -> Replacement | None:
        """Try every witnessed literal replacement, including longer expressions."""
        i = c.site.pos
        best = 0
        out = None
        for w in (1, 2):
            if i + w <= len(c.old):
                x = " ".join(c.old[i : i + w])
                y, n = self.literal.best_for(x + "\t" + partial)
                if n > best:
                    best = n
                    out = Replacement(w, y)
        return out

    def _simple(self, x: str, p: str) -> dict[str, Replacement]:
        graft = p + x[len(p) :]
        h = len(p) - 1
        popular, _ = self.vocab.best_for(p)
        choices = [graft, *(p + x[h + d :] for d in range(5)), p]
        shift = max(choices, key=self.vocab.frequency)
        return {
            "graft": Replacement(1, graft),
            "stop": Replacement(1, p),
            "shift": Replacement(1, shift),
            "popular": Replacement(1, popular or p),
        }

    def _place(self, x: str, p: str, answer: dict[str, Replacement]) -> None:
        h = len(p) - 1
        here = "start" if not h else "end" if h + 1 == len(x) else "middle"
        turn = {"start": "middle", "middle": "end", "end": "start"}
        for label, table in self.locations.items():
            propose = h < len(x) and table.get(x[h]) == p[-1]
            answer["edge_" + label] = answer["graft" if propose else "popular"]
        answer["edge_selected"] = answer["edge_" + here]
        answer["edge_turn"] = answer["edge_" + turn[here]]

    def after(self, c: Cursor, partial: str) -> Changes:
        """Write the rest of the word and any accompanying change in spacing."""
        if not partial or request(c, partial) != partial:
            raise ValueError("Give a prefix ending at the first differing character")
        i = c.site.pos
        answer = self._simple(c.old[i], partial)
        direct = self.direct(c, partial)
        answer["whole"] = direct or answer["shift"]
        found = self.rules.matches(c.old, i, partial)
        # Earlier UTF-8 order of generated spelling and shorter earlier
        # interval break residual ties equally for every comparison.
        found.sort(key=lambda x: (x.y, x.rule.old))
        if found:
            for key in COMPARE:
                d = max(found, key=lambda t, k=key: tally(t, k))
                prop = Replacement(d.rule.old, d.y)
                if key == "joint":
                    answer["only"] = prop
                answer[key] = direct or prop
            d = max(found, key=lambda t: self.vocab.frequency(t.y.partition(" ")[0]))
            answer["frequency"] = direct or Replacement(d.rule.old, d.y)
        else:
            for key in COMPARE:
                answer[key] = answer["whole"]
            answer["only"] = answer["shift"]
            answer["frequency"] = answer["whole"]
        m = earlier(c, partial)
        answer["earlier"] = Replacement(m.prior.rule.old, m.y) if m else answer["joint"]
        answer["common"] = direct or answer["popular"]
        self._place(c.old[i], partial, answer)
        answer["edge_known"] = direct or answer["edge_selected"]
        for key in ("framed", "reversed"):
            answer[key] = (
                self.frames.pick(
                    c,
                    partial,
                    known=direct is not None,
                    reversed_words=key == "reversed",
                )
                or answer["common"]
            )
        answer["project"] = (
            answer["frequency"] if found and not direct else answer["framed"]
        )
        answer["shared"] = answer["project"] if len(partial) > 1 else answer["framed"]
        answer["both"] = answer["earlier"] if m else answer["shared"]
        a = self.initials.alphabet
        for key, table in (("forward", a.forward), ("counterpart", a.link)):
            answer[key] = (
                answer["graft"]
                if table.get(c.old[i][0]) == partial
                else answer["common"]
            )
        answer["long"] = (
            answer["frequency"]
            if found and len(partial) >= 4
            else answer["counterpart"]
        )
        answer["applied"] = answer["earlier"] if m else answer["long"]
        extended = self.initials.within(c.old[i], partial)
        for key in WITHIN:
            answer[key] = (
                Replacement(1, extended[key]) if extended else answer["applied"]
            )
        active = set(self.masks.active(c.old[i], partial))
        for key in MASKS:
            answer["mask_" + key] = answer["graft" if key in active else "popular"]
        return Changes(direct, found, m, answer)
