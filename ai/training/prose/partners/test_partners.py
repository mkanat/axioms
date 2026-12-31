# ruff: file-ignore[pytest-unittest-assertion]
"""Replay small partner ballots with known independent witnesses."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.completion.index import build
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.partners.audit import Audit
from ai.training.prose.partners.exchange import Profiles, select, top
from ai.training.prose.partners.independent import Evidence, separate
from ai.training.prose.partners.ledger import changes
from ai.training.prose.partners.reader import Reader
from ai.training.prose.partners.records import MISSING, Followers, integers, panels
from ai.training.prose.partners.run import STEPS, compile_stage
from ai.training.prose.partners.ties import Ties
from ai.training.prose.prepare import encoded, letters, vocabulary

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.partners.records import Panel


class Partners(unittest.TestCase):
    """Exercise the released executables against independent observations."""

    commands: ClassVar[dict[str, Path]]
    literal: ClassVar[Path]
    root: Path = Path()
    work: Path = Path()

    @property
    def ids(self) -> dict[str, int]:
        """Training spellings in their original order."""
        return vocabulary(self.root / "links" / "index")

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile all the reading and writing stages once."""
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        where = Path(temp.name)
        cls.commands = {stage: compile_stage(stage, where) for stage in STEPS}
        other = where / "literal"
        other.mkdir()
        cls.literal = compile_writer(other)

    @override
    def setUp(self) -> None:
        """Give each check its own training vocabulary and output files."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.work = self.root / "prose" / "partners"

    def run_stage(self, stage: str, *args: str) -> None:
        """Run the stage without printing its progress."""
        subprocess.run(
            [self.commands[stage], self.root, *args],
            check=True,
            stdout=subprocess.DEVNULL,
        )

    def train(self, rows: Sequence[tuple[int, str]]) -> None:
        """Prepare an index and article numbers in the normal training format."""
        source = self.root / "train.txt"
        source.write_text("".join(line + "\n" for _, line in rows), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            build(source, self.root / "links" / "index")
        train = self.root / "prose" / "train"
        train.mkdir(parents=True)
        letters(self.ids, train / "letters")
        (train / "pages").write_bytes(array("I", (i for i, _ in rows)).tobytes())
        self.run_stage("observe")

    def write(self, queries: Sequence[str], cap: int = 32) -> list[Panel]:
        """Run the ordinary prefix-only collection and alignment on these rows."""
        out = self.root / "prose" / "dev"
        out.mkdir(parents=True, exist_ok=True)
        encoded(queries, self.ids, out)
        generate(self.literal, self.root, "dev", 1)
        self.run_stage("collect", "dev")
        self.run_stage("write", "dev", str(cap))
        return list(panels(self.work, "dev", cap))

    def test_transfer(self) -> None:
        """Require two distinct alignments for both endpoints of the new pair."""
        self.train(
            [
                (0, "a b u vv qq none"),
                (1, "lam apple xx zz gm tail"),
                (2, "a b u vv qq none"),
                (3, "bar pear xx plum ng"),
                (4, "a b u yy ff gm hh ii jj kk"),
                (5, "tap j xx zz q"),
                (6, "a b u"),
                (7, "m n xx zz rr"),
                (9, "a apple yy zz gm other"),
                (11, "z pear yy plum ng"),
                (13, "f p yy m m"),
                (15, "p alpha zz beta"),
                (17, "t omega zz theta"),
                (19, "pa alpha ff beta"),
                (21, "za omega ff theta"),
                (23, "far random ff between more"),
                (25, "a b vv qq m"),
                (27, "c d vv qq n"),
            ]
        )
        p = self.write(["a b u xx"])[0]
        changed = self.write(["a b u xx something different"])[0]
        self.assertEqual(p, changed)
        self.assertEqual(p.one.width, 1)
        self.assertEqual(p.width, 3)
        self.assertEqual(p.donors[-1].y, 0)
        self.assertEqual(p.donors[-1].words, (0,) * 6)
        self.assertEqual(p.new_sites, 3)
        self.assertEqual(p.alternatives, 2)
        self.assertEqual(p.choice("one")[0], self.ids["zz"])
        for name in ("any", "pool", "first_twice", "new"):
            self.assertEqual(p.choice(name)[0], self.ids["qq"])
        expected = tuple(self.ids[w] for w in ["ff", "gm", "hh", "ii", "jj", "kk"])
        for name in ("repeated", "twice_hide", "second", "follow", "reciprocal"):
            self.assertEqual(p.choice(name), expected)
            self.assertEqual(p.votes[name].size, 1)
        for name in ("known", "odd_pool", "reciprocal_mirror"):
            self.assertEqual(p.choice(name), MISSING)
        followers = Followers(self.work)
        self.assertTrue(followers.has(p.x, self.ids["zz"]))
        self.assertFalse(followers.has(p.x, self.ids["ff"]))
        Audit(self.root, "dev", 32).check(p)
        replacements = select(Profiles(self.work).alternatives(p))
        self.assertEqual(top(replacements["aligned"]), self.ids["zz"])
        live = Reader(self.root)
        prefix = [self.ids[w] for w in ["a", "b", "u", "xx"]]
        self.assertEqual(live.proposals(prefix), {"novel": expected})
        self.assertIsNone(live.complete(prefix))

    def test_wider_ending(self) -> None:
        """Retain a useful longer ending even if its final triple is too broad."""
        rows = [
            (0, "n a b u yy bb right"),
            (1, "apple xx aa end"),
            (2, "n a b u yy bb right"),
            (3, "pear xx aa end"),
            (4, "n a b u yy bb other"),
            (5, "here xx aa end"),
            (7, "seed xx bb once"),
            (9, "apple yy aa end"),
            (11, "pear yy aa end"),
        ]
        rows.extend((i, "other a b u ww left") for i in range(20, 280))
        self.train(rows)
        reader = Reader(self.root)
        prefix = [self.ids[w] for w in ["n", "a", "b", "u", "xx"]]
        reports = self.write(["n a b u xx", "a b u xx"])
        self.assertEqual(len(reports), 1)
        p = reports[0]
        self.assertEqual(p.width, 4)
        self.assertEqual(reader.proposals(prefix), changes(p))
        expected = (self.ids["bb"], self.ids["right"], 0, 0, 0, 0)
        self.assertEqual(reader.complete(prefix), expected)
        self.assertEqual(reader.complete([len(self.ids), *prefix]), expected)
        self.assertIsNone(reader.complete(prefix[1:]))
        self.assertIsNone(reader.complete([*prefix[:-1], len(self.ids)]))

    def test_tie(self) -> None:
        """Distinguish a tied product from the strongest two-sided alignment."""
        self.train(
            [
                (0, "a b u older bb last"),
                (1, "apple xx aa end"),
                (2, "a b u older bb later"),
                (3, "pear xx aa end"),
                (4, "a b u newer aa first"),
                (5, "here xx cc end"),
                (7, "seed xx bb once"),
                (9, "apple newer aa end"),
                (11, "pear newer aa end"),
                (13, "never newer not now"),
                (15, "big red older gone up"),
                (17, "different blue older far down"),
            ]
        )
        p = self.write(["a b u xx"])[0]
        self.assertTrue(p.votes["product"].flags & 4)
        self.assertEqual(p.choice("product")[0], self.ids["bb"])
        contest = Ties(self.root).resolve(p, "product")
        self.assertEqual((contest.choices, contest.fewest, contest.most), (2, 1, 2))
        self.assertEqual(contest.selected["repeated"], (2, 0))
        self.assertEqual(p.choice("product_repeated")[0], self.ids["aa"])
        Audit(self.root, "dev", 32).check(p)

    def test_exclusions(self) -> None:
        """Exclude the immediate predecessor and every page on the voting side."""
        self.train(
            [
                (0, "a b u yy send"),
                (0, "apple xx away"),
                (0, "pear xx away"),
                (1, "apple xx away"),
                (1, "pear xx away"),
                (2, "a b u yy send"),
                (2, "pear yy away"),
                (3, "pear xx away"),
                (3, "apple yy away"),
                (4, "a b u yy stop"),
                (5, "u yy away"),
                (7, "u yy away"),
            ]
        )
        p = self.write(["a b u xx"])[0]
        self.assertEqual(p.choice("any")[0], self.ids["send"])
        self.assertEqual(p.choice("pool"), MISSING)
        self.assertEqual(p.votes["any"].pages, 2)
        self.assertEqual(p.votes["any"].forms, 1)

    def test_scope(self) -> None:
        """Count support within rows and enforce both frequency boundaries."""
        self.train(
            [
                (0, "p q u yy"),
                (1, "p q u yy"),
                (2, "p q u yy"),
                (3, " ".join(["high"] * 4096)),
                (3, " ".join(["ok"] * 4095)),
                (4, "low low low"),
                (4, "x3 x3 x3 x3"),
                (4, "u two two two two"),
                (4, "q u more more more more"),
            ]
        )
        got = self.write(
            [f"p q u {x}" for x in ["high", "low", "ok", "x3", "two", "more", "absent"]]
        )
        self.assertEqual([p.number for p in got], [11, 19])
        self.assertEqual([p.one.width for p in got], [1, 2])
        self.assertEqual(got[0].choice("any"), (0,) * 6)
        self.assertEqual(got[0].choice("pool"), MISSING)
        self.assertTrue(Followers(self.work).has(got[0].x, 0))

    def test_sampling(self) -> None:
        """Check the reservoir size and the first occurrence per distinct page."""
        self.train([(i, "xx test xx again") for i in range(140)])
        x = self.ids["xx"]
        starts = integers(self.work / "profiles.starts")
        pages = integers(self.work / "profiles.pages")
        profiles = integers(self.work / "profiles")
        self.assertEqual(starts[x + 1] - starts[x], 32)
        self.assertEqual(tuple(pages[2 * x : 2 * x + 2]), (70, 70))
        for side in (0, 1):
            start = 5 * (starts[-1] * side + starts[x])
            seen: set[int] = set()
            for k in range(start, start + 32 * 5, 5):
                p, a, b, c, d = profiles[k : k + 5]
                self.assertEqual((p - 2) % 10, side * 5)
                self.assertEqual((a, b, c, d), (0, 0, self.ids["test"], x))
                seen.add(p)
            self.assertEqual(len(seen), 32)

    def test_harbor(self) -> None:
        """Check the worked example, including the deliberately awkward swap."""
        self.train(
            [
                (0, "at the harbor hotels hosted visitors ."),
                (1, "blue tugboats moved slowly ."),
                (2, "at the harbor hotels hosted guests ."),
                (3, "two tugboats turned around ."),
                (4, "at the harbor ferries carried passengers across the bay ."),
                (5, "old tugboats towed barges ."),
                (7, "three tugboats towed boats ."),
                (9, "blue ferries moved slowly ."),
                (11, "two ferries turned around ."),
                (13, "green ferries departed early ."),
                (15, "ships towed loads ."),
                (17, "crews towed cargo ."),
                (19, "ships carried loads ."),
                (21, "crews carried cargo ."),
                (23, "locals carried lunch ."),
                (25, "tourists near hotels liked seafood ."),
                (27, "new seaside hotels welcomed guests ."),
            ]
        )
        p = self.write(["at the harbor tugboats"])[0]
        names = list(self.ids)
        self.assertEqual(names[p.choice("one")[0]], "towed")
        self.assertEqual(names[p.choice("pool")[0]], "hosted")
        self.assertEqual(
            [names[i] for i in p.choice("reciprocal")],
            ["carried", "passengers", "across", "the", "bay", "."],
        )
        alts = Profiles(self.work).alternatives(p)
        self.assertEqual(names[top(select(alts)["aligned"])], "towed")
        Audit(self.root, "dev", 32).check(p)
        distinct, proof = Evidence(self.root).inspect(p)
        self.assertTrue(distinct)
        self.assertEqual(len(set(proof[2:])), 10)

    def test_article_overlap(self) -> None:
        """Reject a shared article and search past an incompatible first edge."""
        left = [(1, 2), (3, 4)]
        right = [(5, 6), (7, 8)]
        self.assertEqual(separate(left, right, 2), ())
        self.assertEqual(separate(left, [(1, 6), (7, 8)], 9), ())
        self.assertEqual(separate([(1, 5), *left], right, 9), (1, 2, 3, 4, 5, 6, 7, 8))
