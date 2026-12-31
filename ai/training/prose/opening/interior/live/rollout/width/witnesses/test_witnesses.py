"""Check the literal scans, alternate origins and one-position interventions."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Standard library only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.prose.opening.interior.live.reader import Ballot, Interior
from ai.training.prose.opening.interior.live.rollout.batch import Answer, Choice
from ai.training.prose.opening.interior.live.rollout.follow import Route
from ai.training.prose.opening.interior.live.rollout.width.run import Branch, TrialRow
from ai.training.prose.opening.interior.live.rollout.width.witnesses.live import (
    inspect,
    write,
)
from ai.training.prose.opening.interior.live.rollout.width.witnesses.report import (
    check,
    scores,
)
from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import (
    HERE,
    RECORD,
    Counts,
)
from ai.training.prose.opening.interior.live.test_live import EXAMPLE, PROMPT
from ai.training.prose.opening.interior.live.view import custom
from ai.training.prose.opening.run import compile_cpp

OBSERVED = Counts(6, 5, 2, 1, 1, 0, 2, 2)
RAW = (13, 14, 15, 16, 17, 18)
X = Branch(1, 0, 3, 20, RAW)


def synthetic(answer: tuple[int, ...], expected: int) -> Route:
    """Simulate the old branch supported by the direct placement counts."""

    def read(i: int) -> Answer:
        sizes = (9, 6, expected, 1, 1, 1)
        positions = {
            "pair": Choice(RAW, 1) if i == 0 else Choice(answer[i:]),
            "opening_col": Choice((20, 0)),
            "one_col": Choice((20, 0)),
        }
        return Answer(3 + i, sizes[i], i == 0, positions)

    return Route(read, 0, answer)


def prompt_table(
    root: Path,
    prompt: tuple[int, ...],
    ids: list[int],
    branches: list[tuple[Branch, Branch]],
    after: tuple[int, ...],
) -> None:
    """Repeat an opening against different proposed words, keeping the contributor set."""
    starts = array("I")
    data = array("I", [0, 0])
    ties = array("I")
    dest = root / "prose" / "dev"
    dest.mkdir(exist_ok=True)
    with (root / "requests").open("wb") as stream:
        for i, (a, b) in enumerate(branches):
            starts.append(len(data))
            number = len(data) + len(prompt) - i - 3
            ties.extend((number, len(ids), *ids))
            stream.write(TrialRow(number, i, len(prompt), 1, 3, a, b).encode())
            data.extend((*prompt, *after, 0))
    starts.append(len(data))
    (dest / "starts").write_bytes(starts)
    (dest / "text").write_bytes(data)
    (root / "prose" / "opening" / "dev.ties").write_bytes(ties)


class Test(unittest.TestCase):
    """Exercise the real parser, index, live choices and C++ scan on four short files."""

    def test_counts(self) -> None:
        """The same outside document supplies both leaders and one lower proposal."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            p, ids, branches = self.fixture(root)
            output = root / "votes"
            exe = compile_cpp(HERE / "all.cpp", root)
            command = [
                exe,
                root,
                "dev",
                root / "prose" / "opening",
                root / "requests",
                output,
            ]
            prompt_table(root, p, ids, branches, (1, 2, 3))
            subprocess.run(command, check=True, capture_output=True)
            before = output.read_bytes()
            records = list(RECORD.iter_unpack(before))
            self.assertEqual(records[0][1:9], OBSERVED)
            self.assertEqual(records[0][9:], (6, 5, 0, 0, 0, 0, 2, 2))
            self.assertEqual(records[1][1:9], (6, 5, 0, 0, 0, 0, 2, 2))
            for v in records[2:]:
                self.assertEqual(v[1:9], (2, 2, 0, 0, 0, 0, 2, 2))
                self.assertEqual(v[9:], (0,) * 8)
            prompt_table(root, p, ids, branches, (5, 6, 7))
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(before, output.read_bytes())
            broken = [(branches[0][0]._replace(evidence=2), branches[0][1])]
            prompt_table(root, p, ids, broken, (5,))
            result = subprocess.run(command, check=False, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Invalid support", result.stderr)

    def fixture(
        self, root: Path
    ) -> tuple[tuple[int, ...], list[int], list[tuple[Branch, Branch]]]:
        """Write from the prompt and locate all matching openings."""
        files = [
            HERE / "branches.txt",
            *(EXAMPLE / f"{x}.txt" for x in ("aster", "birch", "cedar")),
        ]
        custom(files, root)
        with Interior(root) as reader:
            names = reader.names
            p = names.encode(PROMPT)
            e = reader.inspect(p)
            ballot = reader.offer(e)
            if not isinstance(ballot, Ballot):
                self.fail("Missing double tie")
            decision = inspect(reader, p, "pair")
            self.assertEqual((decision.k, decision.counts), (1, OBSERVED))
            self.assertEqual(decision.act("outside"), "stay")
            self.assertEqual(decision.act("majority"), "opening_col")
            self.assertEqual(decision.act("full_outside"), "opening_col")
            self.assertEqual(decision, inspect(reader, p, "prefix"))
            self.assertEqual(inspect(reader, names.encode("Unobserved"), "pair").k, 0)
            old = write(reader, p, "pair", decision, "outside")
            other = write(reader, p, "pair", decision, "opening_col")
            self.assertEqual(
                names.show(old.words), "jade saw another tall brown wall ."
            )
            self.assertEqual(
                names.show(other.words), "jade watched a bright white gull ."
            )
            self.assertEqual((old.stop, other.stop), ("End", "End"))
            x = Branch(
                1,
                0,
                3,
                names.encode("watched")[0],
                names.encode("jade saw the green glass wall"),
            )
            d = names.encode("jade watched a bright white gull")
            z = x._replace(words=(x.words[0], 0, 0, 0, 0, 0))
            branches = [(x, z)]
            for k in range(1, 6):
                candidate = Branch(k, 6, 2, d[k], (*d[:k], *(0,) * (6 - k)))
                branches.append((candidate, x._replace(k=6, evidence=4)))
            ids = ballot.r.ids
        return p, ids, branches

    def test_paths(self) -> None:
        """The next width and counts must agree, even if the writer disagrees."""
        for name, word in (("outside", 14), ("opening_col", 20)):
            route = synthetic((13, word, 22, 23, 24, 25), 2)
            check(route, "pair", X, OBSERVED)
            values = scores(route, "pair", OBSERVED)
            self.assertEqual(values[name], 6)
            self.assertEqual(values["outside"], values["stay"])
            self.assertEqual(values["majority"], values["opening_col"])
        wrong = synthetic((13, 14, 22), 1)
        with self.assertRaises(ValueError):
            check(wrong, "pair", X, OBSERVED)
        ended = synthetic((13, 0), 1)
        check(ended, "pair", X, OBSERVED)
        self.assertEqual(scores(ended, "pair", OBSERVED)["outside"], 1)


if __name__ == "__main__":
    unittest.main()
