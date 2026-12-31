# ruff: file-ignore[pytest-unittest-assertion]
"""Use an isolated fictitious corpus to exercise training, writing and scoring end to end."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.shapes.rows import HERE, SIMPLE, WORK
from ai.training.simple.shapes.test_compose import TEST, WHO, training_rows


def invent(folder: Path) -> None:
    """Create direct and transferred examples without any material from the workspace."""
    folder.mkdir(parents=True)
    rows = training_rows(folder)
    for side in ("en", "simple"):
        with (folder / f"train.{side}.txt").open("a", encoding="utf-8") as f:
            for r in rows:
                a, b, c = r.parts
                left, right, m = r.links
                if side == "en":
                    print(*a, *left, *b, *right, *c, ".", file=f)
                else:
                    print(*a, *c, ".", *m, *b, ".", file=f)
            # Sufficient background to make the repeated names uncommon.
            print(*(("neutral",) * 4000), ".", file=f)
        for partition in ("calibrate", "dev"):
            with (folder / f"{partition}.{side}.txt").open(
                "w", encoding="utf-8"
            ) as out:
                if side == "en":
                    print(*TEST, ".", "she", "made", "another", ".", file=out)
                    print(
                        "another",
                        "first",
                        "opening",
                        "with",
                        "visible",
                        "words",
                        ".",
                        file=out,
                    )
                else:
                    print(*TEST[: -len(WHO)], ".", "she", *WHO[1:], ".", file=out)
                    print("short", "phrase", ".", file=out)
                print("incomplete", file=out)
            (folder / f"{partition}.clean").write_text("0\n1\n2\n", encoding="ascii")


def stage(folder: Path, module: str, *args: str) -> None:
    """Run a published command in a new working directory with local Python sources."""
    env = {**os.environ, "PYTHONPATH": str(HERE.resolve().parents[3])}
    command = [sys.executable, "-m", f"ai.training.simple.shapes.{module}", *args]
    result = subprocess.run(
        command, cwd=folder, env=env, check=False, capture_output=True, text=True
    )
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)


@unittest.skipUnless(shutil.which("g++"), "compiled workflow requires g++")
class TestWorkflow(unittest.TestCase):
    """Reproduce every aggregate on two mock development files."""

    def test_stages(self) -> None:
        """Carry an unseen name to both orderings and recover it from the proposals."""
        with TemporaryDirectory(dir=WORK if WORK.exists() else None) as dirname:
            root = Path(dirname).resolve()
            if SIMPLE.is_absolute():
                self.fail("Artificial data must remain isolated")
            invent(root / SIMPLE)
            stage(root, "run", "train")
            stage(root, "run", "issue", "calibrate", "dev")
            stage(root, "run", "score", "calibrate", "dev")
            stage(root, "replay", "--matrix", "dev")
            stage(root, "panel", "pilot")
            stage(root, "archive", "pilot")
            counts = root / WORK / "dev" / "composition" / "main" / "population.tsv"
            table = dict(
                line.split("\t")
                for line in counts.read_text(encoding="utf-8").splitlines()
            )
            self.assertEqual(table["pages"], "3")
            self.assertEqual(table["both_paths"], "1")
            self.assertEqual(table["early_blind"], "1")
            self.assertEqual(table["late_blind"], "1")
            self.assertTrue((root / WORK / "results" / "local.tsv").is_file())
