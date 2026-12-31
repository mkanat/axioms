"""Answer a new integer prefix directly from training, without a held-out ledger."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.exchange import Profiles
from ai.training.prose.partners.frames import frames, supported
from ai.training.prose.partners.ledger import METHODS
from ai.training.prose.partners.records import integers

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.frames import Row


def vote(options: list[Words], direct: Counter[int] | None) -> Words:
    """Choose by column. Input order fixes ties independently in every group."""
    for k in range(6):
        counts = Counter(w[k] for w in options)
        if direct is not None and k == 0:
            for word in counts:
                counts[word] *= direct[word]
        chosen = max(counts, key=counts.__getitem__)
        options = [w for w in options if w[k] == chosen]
        if not chosen or len(options) == 1:
            break
    return options[0]


class Reader:
    """Use positive training IDs and arbitrary fresh IDs for unknown Masses."""

    def __init__(self, base: Path = ROOT) -> None:
        """Open the prepared training index and two article samples."""
        index = base / "links" / "index"
        self.text = integers(index / "text")
        self.starts = integers(index / "starts")
        self.positions = integers(index / "positions")
        self.counts = integers(index / "counts")
        self.pages = integers(base / "prose" / "train" / "pages")
        self.profiles = Profiles(base / "prose" / "partners")
        self.vocab = len(self.counts) - 1

    def _posts(self, prefix: Words) -> memoryview[int]:
        """Find every pair or triple with this exact ordering and spacing."""
        start, stop = self.counts[prefix[-1] : prefix[-1] + 2]

        def key(p: int) -> int:
            previous = self.text[p - 1]
            return previous * self.vocab + self.text[p - 2] if previous else 0

        a = prefix[-2] * self.vocab
        if len(prefix) == 3:
            a += prefix[-3]
        b = a + (self.vocab if len(prefix) == 2 else 1)
        lo = bisect_left(self.positions, a, start, stop, key=key)
        hi = bisect_left(self.positions, b, lo, stop, key=key)
        return self.positions[lo:hi]

    def _page(self, p: int) -> int:
        """Read the dense article ordinal of a training position."""
        return self.pages[bisect_right(self.starts, p) - 1]

    def _earlier(self, opening: Words) -> list[int]:
        """Find the longest ending with three article witnesses, then apply the cap."""
        prior: list[int] = []
        best: memoryview[int] | None = None
        offset = 0
        for width in range(3, len(opening) + 1):
            suffix = opening[-width:]
            if suffix[0] >= self.vocab:
                break
            if prior and len(prior) <= 256:
                sites = [p for p in prior if self.text[p - width + 1] == suffix[0]]
                if len({self._page(p) for p in sites}) < 3:
                    break
            else:
                # A too-common triple can be part of an admissible longer
                # ending. Try its rarest known triple before enumerating it.
                postings = self._posts(suffix[:3])
                if best is None or len(postings) < len(best):
                    best, offset = postings, width - 3
                sites = []
                articles: set[int] = set()
                for pos in best:
                    end = pos + offset
                    if (
                        end + 1 >= width
                        and tuple(self.text[end + 1 - width : end + 1]) == suffix
                    ):
                        sites.append(end)
                        articles.add(self._page(end))
                        if len(articles) >= 3 and len(sites) > 256:
                            break
                if len(articles) < 3:
                    break
            prior = sites
        return sorted(prior) if len(prior) <= 256 else []

    def _literal_first(self, x: int, direct: Counter[int]) -> int:
        """Recover a tied first choice in the literal x column by source order."""
        most = max(direct.values())
        options = {k for k, n in direct.items() if n == most}
        if len(options) == 1:
            return next(iter(options))
        start, stop = self.counts[x : x + 2]
        first = min(
            s for s in self.positions[start:stop] if self.text[s + 1] in options
        )
        return self.text[first + 1]

    def _donates(self, origins: list[Row], side: int, skip: set[int], f: int) -> bool:
        """Require another alignment between f and some witnessed +1 of x."""
        evidence = list(self.profiles.examples(f, side, skip).values())
        if len(evidence) < 2:
            return False
        patterns = frames(evidence)
        for z in {r.right[0] for r in origins} - {0, f}:
            rows = list(self.profiles.examples(z, side, skip).values())
            if len(rows) >= 2 and supported(patterns, frames(rows))[1]:
                return True
        return False

    def _ballots(
        self, x: int, left: int, earlier: list[int], direct: Counter[int]
    ) -> dict[str, list[Words]]:
        """Learn partners on the article half opposite the donating occurrence."""
        groups: dict[str, list[Words]] = {
            "product": [],
            "product_repeated": [],
            "reciprocal": [],
        }
        origins = [list(self.profiles.examples(x, h, {left}).values()) for h in (0, 1)]
        anchors = [frames(rows) for rows in origins]
        for pos in earlier:
            y = self.text[pos + 1]
            side = 1 - self._page(pos) % 2
            partners = list(self.profiles.examples(y, side, {left}).values())
            if min(len(origins[side]), len(partners)) < 2:
                continue
            ending = tuple(self.text[pos + 2 : pos + 8])
            if 0 in ending:
                ending = ending[: ending.index(0)]
            ending += (0,) * (6 - len(ending))
            f = ending[0]
            if f in direct:
                groups["product"].append(ending)
            if supported(anchors[side], frames(partners))[1]:
                if f in direct:
                    groups["product_repeated"].append(ending)
                elif self._donates(origins[side], side, {x, y}, f):
                    groups["reciprocal"].append(ending)
        return groups

    def proposals(self, prefix: Sequence[int]) -> dict[str, Words]:
        """Return only the variants which would change the literal first choice."""
        visible = tuple(prefix)
        if any(v <= 0 for v in visible):
            raise ValueError("Supply positive IDs from a single open paragraph")
        if len(visible) < 4 or max(visible[-4:]) >= self.vocab:
            return {}
        x = visible[-1]
        begin, end = self.profiles.follows.starts[x : x + 2]
        if begin == end or self._posts(visible[-2:]):
            return {}
        earlier = self._earlier(visible[:-1])
        if not earlier:
            return {}
        direct = Counter(self.profiles.follows.words[begin:end])
        first = self._literal_first(x, direct)
        groups = self._ballots(x, visible[-2], earlier, direct)
        out: dict[str, Words] = {}
        for name, rule in METHODS.items():
            if groups[rule]:
                words = vote(groups[rule], None if rule == "reciprocal" else direct)
                if words[0] != first:
                    out[name] = words
        return out

    def complete(self, prefix: Sequence[int]) -> Words | None:
        """Return six IDs padded at End or None to retain the one-column control."""
        return self.proposals(prefix).get("replies")
