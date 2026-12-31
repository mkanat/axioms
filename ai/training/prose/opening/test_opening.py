# ruff: file-ignore[pytest-unittest-assertion]
"""Check complete small inventories, both writing paths and the two thresholds."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, NamedTuple, override

from ai.training.completion.index import build
from ai.training.prose.opening import direct
from ai.training.prose.opening.combine import generate
from ai.training.prose.opening.ledger import (
    CODE,
    DATA,
    FRAME,
    WRITTEN,
    Matrix,
    Text,
    Vote,
    decisions,
    mapped,
    numbers,
)
from ai.training.prose.opening.run import compile_cpp
from ai.training.prose.prepare import encoded, letters, vocabulary

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.prose.opening.ledger import (
        Decision,
        Site,
        Tokens,
    )


def write(path: Path, values: Sequence[int]) -> None:
    """Store the fixture as little-endian IDs."""
    path.write_bytes(array("I", values).tobytes())


def suffix(p: Tokens, rows: Sequence[Tokens]) -> int:
    """Compute the length of the longest suffix present in any training row."""
    for w in range(len(p), 0, -1):
        if any(a[q : q + w] == p[-w:] for a in rows for q in range(len(a) - w + 1)):
            return w
    return 0


def payload(d: Decision, train: Text, p: Tokens, matrix: Matrix, w: int) -> Tokens:
    """Reconstruct both live answers from saved addresses and visible positions."""
    result: list[int] = []
    for vote in (d.move, d.step):
        donor = matrix.site(vote.index)
        result.append(int(d.length > w or donor.step < 6))
        if vote == d.move and len(result) == 1:
            result.extend((d.length, d.width, d.left, d.right))
        origin = train.starts[donor.row] + donor.cut - 1
        result.extend((donor.step, vote.votes, vote.tie, origin, donor.width))
        reply = donor.answer(train, p, d.width)
        result.extend(reply)
        result.extend([0] * (6 - len(reply)))
    return tuple(result)


class Fixture(NamedTuple):
    """All input tables generated for one tiny corpus."""

    train: Text
    dev: Text
    rows: list[Tokens]
    pages: Sequence[int]
    alpha: bytes
    frequency: list[int]
    matrix: Matrix

    def prompts(self) -> Iterator[Tokens]:
        """Iterate over every nonempty opening."""
        for i in range(len(self.dev.starts) - 1):
            paragraph = tuple(self.dev.row(i))
            for q in range(1, len(paragraph) + 1):
                yield paragraph[:q]


class Suite(unittest.TestCase):
    """Match an independent Python enumeration at every query in small examples."""

    programs: ClassVar[dict[str, Path]]
    root: Path = Path()
    out: Path = Path()

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile each binary once."""
        t = TemporaryDirectory(dir=DATA if DATA.is_dir() else None)
        cls.addClassCleanup(t.cleanup)
        cls.programs = {
            name: compile_cpp(CODE / f"{name}.cpp", Path(t.name))
            for name in ("train", "select", "write", "live")
        }

    @override
    def setUp(self) -> None:
        """Prepare isolated input files in the shared layout."""
        t = TemporaryDirectory(dir=DATA if DATA.is_dir() else None)
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.out = self.root / "prose" / "opening"
        for name in ("opening", "literal", "train", "dev"):
            (self.root / "prose" / name).mkdir(exist_ok=True, parents=True)

    def prepare(
        self, rows: Sequence[str], pages: Sequence[int], examples: Sequence[str]
    ) -> Fixture:
        """Assign training IDs then introduce new spellings on held-out pages."""
        data = self.root / "train"
        data.write_text("\n".join(rows) + "\n", encoding="utf-8")
        index = self.root / "links" / "index"
        with redirect_stdout(io.StringIO()):
            build(data, index)
        ids = vocabulary(index)
        train = Text(index)
        tokens = [tuple(train.row(i)) for i in range(len(rows))]
        write(self.root / "prose" / "train" / "pages", pages)
        letters(ids, self.out / "train.letters")
        counts = Counter(x for r in tokens for x in r)
        frequency = [counts[i] for i in range(len(ids))]
        target = self.root / "prose" / "dev"
        encoded(examples, ids, target)
        letters(ids, self.out / "dev.letters")
        dev = Text(target)
        alpha = (self.out / "dev.letters").read_bytes()
        with TemporaryDirectory(dir=self.out) as folder:
            subprocess.run(
                [self.programs["train"], self.root, self.out, folder],
                check=True,
                capture_output=True,
            )
        return Fixture(train, dev, tokens, pages, alpha, frequency, Matrix(self.out))

    def replay(self, tier: int = 0, workers: int = 2) -> list[Decision]:
        """Run the compiled capture, tally and tie-recording passes."""
        path = self.out / ("dev.scaled.votes" if tier else "dev.votes")
        args = [self.root, self.out, "dev", str(tier), self.out / "choices"]
        subprocess.run(
            [self.programs["select"], *args], check=True, capture_output=True
        )
        subprocess.run(
            [self.programs["write"], *args, path, str(workers), self.out / "dev.ties"],
            check=True,
            capture_output=True,
        )
        return list(decisions(path))

    def sites(self, case: Fixture, groups: direct.FrameTable) -> dict[Site, int]:
        """Check every training frame, including sites with no return."""
        m = case.matrix
        valid = {
            k: g for k, g in groups.items() if direct.enough(g, case.rows, case.pages)
        }
        result: dict[Site, int] = {}
        for entry in FRAME.iter_unpack(m.frames):
            left, right, tier, start, n = entry[:2], entry[2:5], *entry[5:]
            self.assertEqual(tier, 0)
            actual = list(valid.pop((left, right)))
            expected = [m.site(i) for i in range(start, start + n)]
            self.assertEqual(actual, expected)
            result.update({site: start + i for i, site in enumerate(actual)})
        self.assertEqual(valid, {})
        return result

    def compare(
        self,
        d: Decision,
        match: direct.Aligned,
        case: Fixture,
        site_ids: dict[Site, int],
    ) -> None:
        """Verify anchors and all five independently computed votes."""
        self.assertEqual(
            (d.width, d.left, d.right, d.exact, d.length),
            (match.width, match.left, match.right, match.exact, match.length),
        )
        self.assertEqual(d.original, direct.stats(match.group, case.pages))
        self.assertEqual(d.retained, direct.stats(match.best, case.pages))
        self.assertEqual(d.first, site_ids[next(iter(match.best))])
        for v, group, w, col in (
            (d.earlier, match.group, d.width, False),
            (d.move, match.best, d.width, False),
            (d.literal, match.best, 0, False),
            (d.step, match.best, d.width, True),
            (d.column, match.best, 0, True),
        ):
            site, vote = direct.choose(group, case.rows, w, column=col)
            self.assertEqual(v, Vote(vote.votes, vote.tie, site_ids[site]))

    def live(self, lines: list[str], widths: list[int], answers: list[Tokens]) -> None:
        """Compare the interactive binary to the two compact answer tables."""
        value = subprocess.check_output(
            [self.programs["live"], self.root], input="\n".join(lines) + "\n", text=True
        )
        self.assertEqual(
            answers, [tuple(map(int, line.split())) for line in value.splitlines()]
        )
        write(self.root / "prose" / "literal" / "dev.one", widths)
        generate(self.root, self.out, self.out, "dev", scaled=False)
        expected = [(i, *a[10:16]) for i, a in enumerate(answers) if a[0]]
        columns = [(i, *a[22:]) for i, a in enumerate(answers) if len(a) > 1 and a[16]]
        self.assertEqual(
            expected, list(WRITTEN.iter_unpack(mapped(self.out / "dev.primary")))
        )
        self.assertEqual(
            columns, list(WRITTEN.iter_unpack(mapped(self.out / "dev.column")))
        )

    def verify(self, case: Fixture) -> list[Decision]:
        """Rebuild every anchor, retained voter, choice and serving result."""
        groups = direct.observations(case.rows, case.alpha, case.frequency, 0)
        site_ids = self.sites(case, groups)
        issued = self.replay()
        expected_queries: list[int] = []
        ties: list[int] = []
        widths: list[int] = []
        lines: list[str] = []
        answers: list[Tokens] = []
        for n, p in enumerate(case.prompts()):
            width = suffix(p, case.rows)
            widths.extend((width, 0, 0, 0, 0, 0, 0, 0))
            flags = "".join(str(case.alpha[x]) for x in p[:5])
            lines.append(" ".join(map(str, (width, len(p), flags, *p))))
            match = direct.align(
                p,
                direct.widths(p, case.alpha, case.frequency, 0),
                groups,
                case.rows,
                case.pages,
            )
            if match is None:
                answers.append((0,))
                continue
            d = issued[len(expected_queries)]
            expected_queries.append(n)
            answers.append(payload(d, case.train, p, case.matrix, width))
            self.compare(d, match, case, site_ids)
            if (
                d.move.tie
                and d.length < len(p) - d.width
                and d.left + 3 < len(p) - d.width
            ):
                ties.extend((n, d.retained.sites, *(site_ids[s] for s in match.best)))
        self.assertEqual(expected_queries, [x.number for x in issued])
        self.assertEqual(tuple(ties), tuple(numbers(self.out / "dev.ties")))
        self.live(lines, widths, answers)
        return issued

    def test_boundary(self) -> None:
        """Exclude multiple rows on one page and three pages with the same X."""
        rows = [
            "red a b c d e red",
            "blue a b c d e blue",
            "green a b c d e green",
            "red f g h i j red",
        ]
        case = self.prepare(
            rows + [rows[-1]] * 2,
            [0, 0, 1, 2, 3, 4],
            ["orange a b c d e", "orange f g h i j"],
        )
        self.assertEqual(self.verify(case), [])

    def test_positions(self) -> None:
        """Include unequal widths, End, disputed votes, partial returns and sparse sites."""
        rows = [
            "red a b c d e was red when last seen .",
            "blue sea a b c d e was blue sea when last seen .",
            "green a b c d e was green when last seen .",
            "red a b extra c d e was not seen",
            "amber a b c d e",
            "violet a b c d e",
            "tulip f g past h i j tulip fin",
            "pearl f g by h i j pearl win",
            "brass f g sun h i j brass tin",
            "blue sea k l m n o x . . . . blue sea",
            "sand castle k l m n o x . . . . sand castle",
            "forest pool k l m n o x . . . . forest pool",
        ]
        case = self.prepare(
            rows,
            list(range(len(rows))),
            [
                "unknown name a b c d e was nothing",
                "unknown name a b c d e now",
                "gold f g new h i j",
                "new title k l m n o",
                "A b",
            ],
        )
        got = self.verify(case)
        first = [x for x in got if x.cut == 7 and x.row in {0, 1}]
        self.assertEqual(len(first), 2)
        self.assertEqual(first[0].move, first[1].move)
        self.assertEqual((first[0].retained.sites, first[0].move.votes), (5, 3))
        self.assertTrue(any(x.move.tie and x.length < x.cut - x.width for x in got))
        self.assertTrue(any(case.matrix.site(x.move.index).step == 5 for x in got))
        self.assertEqual(got, self.replay(workers=1))

    def test_frequency(self) -> None:
        """Changing only the frequency cutoff admits a frame with a common first word."""
        rows = [
            "red a b c d e red",
            "blue a b c d e blue",
            "common a b c d e common",
            "! " + "common " * 99998,
        ]
        self.prepare(rows, [0, 1, 2, 3], ["new a b c d e"])
        self.assertEqual(self.replay(), [])
        scaled = self.replay(tier=1)
        self.assertEqual(len(scaled), 1)
        self.assertEqual(scaled[0].move.votes, 3)

    def test_extensions(self) -> None:
        """Exercise the fast extension lookup, exact P precedence and repeated requests."""
        rows = [f"{name} a b g h c d e {name} ." for name in ("red", "blue", "green")]
        rows.extend(
            [
                "white a b u v c d e white",
                "black a b y z c d e black",
                "ivory a b c d e ivory",
            ]
        )
        rows.extend(["grey a b g z c d e hi"] * 140)
        examples = [
            "new a b g x c d e",
            "new a b t z c d e",
            "new a b t u c d e",
            "new a b c d e",
            "new a b g h c d e",
        ]
        # At least 145 disjoint queries select the base pair.
        case = self.prepare(
            rows, list(range(len(rows))), [*examples, *(["extra a b t u c d e"] * 145)]
        )
        issued = self.verify(case)
        self.assertTrue(any(x.left + x.right > 5 for x in issued))
        self.assertTrue(any(x.exact and x.retained.sites == 1 for x in issued))

    def test_inputs(self) -> None:
        """Reject extra positions and known invalid IDs in the visible prompt."""
        self.prepare(["a b c"], [0], ["x"])
        for line in ("3 1 1 2", "0 1 1 0", "0 1 1 1 2", "0 2 1 1 2", "0 1 0 1"):
            res = subprocess.run(
                [self.programs["live"], self.root],
                input=line,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 1)
