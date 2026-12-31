"""Check exact and unresolved author labels with both readers."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.prose.opening.interior.meaning.ledger import EXACT, questions
from ai.training.prose.opening.interior.meaning.parity import independent
from ai.training.prose.opening.interior.meaning.run import HERE
from ai.training.prose.opening.interior.meaning.test_meaning import labels
from ai.training.prose.opening.interior.test_transfer import prepare_test, prepare_train
from ai.training.prose.opening.run import compile_cpp


class Test(unittest.TestCase):
    """Check link fields with independent readers before processing real records."""

    def test_same(self) -> None:
        """Check declared title status against presence of a page number."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            prepare_train(root)
            prepare_test(root)
            transfer = compile_cpp(HERE.parent / "transfer.cpp", root)
            align = compile_cpp(HERE / "align.cpp", root)
            common = compile_cpp(HERE / "labels.cpp", root)
            replay = independent(root)
            base = [root, "dev", root]
            prior = root / "prior"
            dest = root / "reply"
            subprocess.run(
                [transfer, *base, root / "dev"], check=True, capture_output=True
            )
            subprocess.run([align, *base, root, prior], check=True, capture_output=True)
            labels(root, 1)
            titles = root / "links" / "dev.targets"
            for page, status in (
                ("12", "exact"),
                ("-", "ambiguous"),
                ("-", "unresolved"),
            ):
                raw = f"1\t{page}\t{status}\tFirst\n".encode()
                titles.with_suffix(".targets.tsv").write_bytes(raw)
                titles.with_suffix(".targets.idx").write_bytes(
                    array("Q", [0, len(raw)])
                )
                subprocess.run(
                    [common, *base, prior, dest], check=True, capture_output=True
                )
                original = dest.read_bytes()
                q, v = next(questions(dest))
                self.assertEqual(bool(q.flags & EXACT), status == "exact")
                self.assertEqual([r.key for r in v], [2, 1])
                subprocess.run(
                    [replay, *base, prior, dest], check=True, capture_output=True
                )
                self.assertEqual(dest.read_bytes(), original)
            titles.with_suffix(".targets.tsv").write_bytes(raw.replace(b"-", b"1"))
            result = subprocess.run(
                [replay, *base, prior, dest], check=False, capture_output=True
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Inconsistent destination", result.stderr)


if __name__ == "__main__":
    unittest.main()
