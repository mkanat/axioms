"""Validate the optimized deltas and contributor vote on direct visible prompts."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from itertools import product
from pathlib import Path

from ai.training.prose.opening.interior import test_transfer as fixture
from ai.training.prose.opening.interior.sensitivity.audit import (
    Replay,
    changes,
    replaced,
    score,
)
from ai.training.prose.opening.interior.sensitivity.ledger import cases, tracks
from ai.training.prose.opening.interior.sensitivity.run import HERE, Paths
from ai.training.prose.opening.ledger import Text, numbers
from ai.training.prose.opening.run import compile_cpp

QUERY = (1, 1, 2, 3, 4)
SPANS = ((9, 2, 7, 6, 8), (9, 2, 6, 6, 1, 2, 8), (9, 6, 7, 8))


def fixture_rows(root: Path) -> None:
    """Replace the toy interiors, preserving all original lengths and anchors."""
    fixture.prepare_train(root)
    fixture.prepare_test(root)
    source = root / "links" / "index"
    row = Text(source)
    train = array("I", row.text)
    for i, span in enumerate(SPANS):
        start = row.starts[i] + 3
        train[start : start + len(span)] = array("I", span)
    (source / "text").write_bytes(train)
    counts = array("I", [0])
    for i in range(64):
        counts.append(counts[-1] + (train.count(i) if i else 0))
    (source / "counts").write_bytes(counts)
    folder = root / "prose" / "dev"
    target = array("I", numbers(folder / "text"))
    target[6:11] = array("I", QUERY)
    (folder / "text").write_bytes(target)
    (folder / "pages").write_bytes(array("I", [7]))
    exposure = root / "prose" / "overlap"
    exposure.mkdir()
    (exposure / "dev.six").write_bytes(array("I", [0] * (len(target) - 3)))
    (exposure / "dev.rows").write_bytes(array("I", [0, 0]))


class Tests(unittest.TestCase):
    """Check multiple maxima, repeated spellings, both signed ends and End."""

    def test_deltas(self) -> None:
        """Every binary prompt through length five and every donor, even empty."""
        seq = [t for n in range(6) for t in product((1, 2), repeat=n)]
        pairs = list(product(seq[1:], seq))
        prompts = "\n".join(
            " ".join(map(str, (len(x), len(y), *x, *y))) for x, y in pairs
        )
        with tempfile.TemporaryDirectory() as path:
            exe = compile_cpp(HERE / "test_effect.cpp", Path(path))
            rows = subprocess.check_output([exe], input=prompts + "\n", text=True)
        for (x, y), line in zip(pairs, rows.splitlines(), strict=True):
            prior = score(x, y)
            desired = list(prior)
            for i, v in enumerate(x):
                after = score(replaced(x, i), y)
                desired.append(changes(prior, after) | int(v in y))
                tie, mass, reverse, equal = after.keys(abs(len(x) - len(y)))
                desired.extend(
                    (*tie, *mass, 0, 0, *reverse, equal[0], 2**32 - 1 + equal[1], 0)
                )
            self.assertEqual(list(map(int, line.split())), desired, (x, y))

    def check_choices(self, root: Path) -> None:
        """Verify all four edits and isolate the shifted displacement."""
        p = Paths(root, root, root, root)
        (c,) = cases(p, "dev")
        r = Replay(p, "dev")
        visible = tuple(r.target.row(0, c.ballot.cut))
        t = c.track
        at = list(range(t.start, t.start + t.n))
        r.votes(c, at, [visible, *(replaced(visible, i) for i in at)])
        self.assertEqual((t.start, t.n), (5, 4))
        self.assertEqual(t.candidate(t.original[0]), fixture.NEW)
        f, labels = t.edit(5)
        self.assertEqual(f & 254, 4)
        self.assertEqual(labels[1:], t.original[1:])
        self.assertEqual(t.candidate(labels[0]), fixture.OLD)
        self.assertTrue(f & 4096)
        self.assertTrue(f & 256)
        self.assertRaises(IndexError, t.edit, 4)

    def test_pure_shift(self) -> None:
        """Remove one repeated word. Only S may change, breaking the old decision."""
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            fixture_rows(root)
            transfer = compile_cpp(HERE.parent / "transfer.cpp", root)
            subprocess.run(
                [transfer, root, "dev", root, root / "dev"],
                check=True,
                capture_output=True,
            )
            binary = compile_cpp(HERE / "probe.cpp", root)
            dest = root / "dev.tracks"
            command = [binary, root, "dev", root, root, dest]
            subprocess.run(command, check=True, capture_output=True)
            self.check_choices(root)
            measure = compile_cpp(HERE / "measure.cpp", root)
            results = subprocess.check_output(
                [measure, root, "dev", root, root, root], text=True
            )
            self.assertIn(
                "edit isolated tie 1 1 1 1 0 0 0 0 1 1 1 1 1 0 1 0 1 ", results
            )
            words = root / "prose" / "dev" / "text"
            data = array("I", numbers(words))
            data[-7:-1] = array("I", fixture.OLD)
            words.write_bytes(data)
            raw = dest.read_bytes()
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(raw, dest.read_bytes())
            dest.write_bytes(raw[:-4])
            self.assertRaisesRegex(
                ValueError, "Invalid trial layout", list, tracks(dest)
            )


if __name__ == "__main__":
    unittest.main()
