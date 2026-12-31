# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise the independent recount using a direct enumeration and tiny files."""

from __future__ import annotations

from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from ai.training.prose.opening.following.replay import Ballots, Query, moving, quality
from ai.training.prose.opening.ledger import DATA, FRAME, SITE, Stats, Vote


class Recount(TestCase):
    """Check signed end agreement, markers, earlier stops and site order."""

    def test_lengths(self) -> None:
        """Compare every short binary string pair against all disjoint flanks."""
        rows = [p for n in range(5) for p in product((1, 2), repeat=n)]
        for a, b in product(rows, repeat=2):
            limit = min(len(a), len(b))
            n = max(
                i + j
                for i in range(limit + 1)
                for j in range(limit - i + 1)
                if a[:i] == b[:i] and a[len(a) - j :] == b[len(b) - j :]
            )
            self.assertEqual(quality(a, b), (a == b, n))

    def test_markers(self) -> None:
        """Constrain complete Y in training while allowing partial X in output."""
        p = (6, 5, 4, 3, 2, 1, 7)
        self.assertEqual(moving((1, 7), p, 3), (5, (6, 5, 4, 3, 2, -3)))
        self.assertEqual(moving((1, 7), p[:-1], 2), (6, p[:6]))
        self.assertEqual(moving((2, 1), (2, 1), 1), (0, (-1, 0)))

    def test_voters(self) -> None:
        """Combine three lengths of Y with the same relative trailing words."""
        with TemporaryDirectory(dir=DATA if DATA.exists() else None) as temp:
            path = Path(temp)
            source = path / "links" / "index"
            source.mkdir(parents=True)
            articles = path / "prose" / "train"
            articles.mkdir(parents=True)
            (articles / "pages").write_bytes(array("I", range(4)).tobytes())
            p = (10, 11, 12, 13, 14)
            (path / "frames").write_bytes(FRAME.pack(*p, 0, 0, 4))
            text = array("I", [0, 0])
            starts = array("I")
            with (path / "sites").open("wb") as f:
                for i, y in enumerate(((21,), (22, 23), (24, 25, 26), (27,))):
                    starts.append(len(text))
                    repeated = y if i < 3 else (28,)
                    text.extend((*y, *p, 99, *repeated, 8, 7, 6, 5, 4, 3, 2, 1, 0))
                    f.write(
                        SITE.pack(i, len(y) + len(p), len(y), 1 if i < 3 else 6, 0, 0)
                    )
            starts.append(len(text))
            (source / "text").write_bytes(text.tobytes())
            (source / "starts").write_bytes(starts.tobytes())
            q = Query(0, 2, 2, 3, p)
            vote = Ballots(path, path).vote(q)
            self.assertEqual(vote.original, Stats(4, 4, 3))
            self.assertEqual(vote.held, vote.original)
            self.assertEqual(vote.vote, Vote(3, 0, 0))
            self.assertEqual(vote.supporters, (0, 1, 2))
            self.assertEqual(vote.output((66, 67)), (99, 66, 67, 8, 7, 6))
