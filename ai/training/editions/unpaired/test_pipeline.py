# ruff: file-ignore[pytest-unittest-assertion]
"""Run the entire two-direction comparison on a tiny corpus with known structure."""

from __future__ import annotations

import io
import unittest
from contextlib import chdir, redirect_stdout
from string import ascii_lowercase
from tempfile import TemporaryDirectory

from ai.training.corpus.editions.lookup import DEST, EDITIONS
from ai.training.editions.unpaired import intervene, prepare, recovery, report, transfer
from ai.training.editions.unpaired.cohort import OUT, PILOT, directions
from ai.training.editions.unpaired.controls import CONDITIONS, load
from ai.training.editions.unpaired.seal import verify
from ai.training.editions.unpaired.write.run import OUT as LEDGERS
from ai.training.editions.unpaired.write.run import Job, compile_program, seal, write
from ai.training.editions.unpaired.write.score import score


def name(i: int) -> str:
    """Use only letters, so the discovery input keeps the name."""
    a, b = divmod(i, len(ascii_lowercase))
    return ascii_lowercase[a] + ascii_lowercase[b]


def example(i: int, edition: str, split: str) -> str:
    """Require rediscovery of every third training pair."""
    subject = ("miss" if split == "train" else "sir") + name(i)
    action = ("call" if edition == "bbe" else "tell") + name(i // 3)
    if split == "dev":
        action = "review"
    group = "group" if i % 3 != 2 or edition == "bbe" else "party"
    later = ("wave" if edition == "bbe" else "greet") + name(i // 3)
    if i % 3 == 1:
        later = "listen"
    return f"{subject} came to {action} the {group}{name(i)} at the meeting this morning and chose to {later} .\n"


def example_data() -> None:
    """Use purely synthetic texts in a temporary working directory."""
    DEST.mkdir(parents=True)
    for split, book, n in (("train", "GEN", 192), ("dev", "EZR", 6)):
        (DEST / f"{split}.ids").write_text(
            "".join(f"{book}\t1\t{i + 1}\n" for i in range(n)), encoding="utf-8"
        )
        for e in EDITIONS:
            (DEST / f"{split}.{e}.txt").write_text(
                "".join(example(i, e, split) for i in range(n)), encoding="utf-8"
            )


class Pipeline(unittest.TestCase):
    """Require exact hands-off transfer of both the original and the new pairs."""

    def test_pair_to_reply(self) -> None:
        """Check every condition, handoff and ledger before scoring the replies."""
        with TemporaryDirectory() as tmp, chdir(tmp), redirect_stdout(io.StringIO()):
            example_data()
            prepare.run("pilot", 1)
            folder = OUT / PILOT[0]
            self.assertEqual(len(load(folder / "align" / "first.ids")), 128)
            self.assertEqual(len(load(folder / "align" / "second.ids")), 192)
            self.assertEqual(
                (folder / "pairs" / "second.tsv").read_bytes(),
                (folder / "pairs" / "oracle.tsv").read_bytes(),
            )
            program = compile_program()
            jobs = [
                Job(key, OUT / key, LEDGERS / key, tuple(sorted(CONDITIONS)))
                for key in directions(PILOT)
            ]
            for job in jobs:
                for c in job.conditions:
                    write(program, job.train(c), job.requests, job.ledger(c))
                seal(job)
                verify(job.direction)
                self.assertEqual(
                    job.ledger("second").read_bytes(), job.ledger("oracle").read_bytes()
                )
                # The new association is the second observation for the exchange.
                x, y = (
                    (job.root / "evaluation.tsv")
                    .read_text(encoding="utf-8")
                    .splitlines()[0]
                    .split("\t")[-2:]
                )
                self.assertEqual(
                    job.ledger("first")
                    .read_text(encoding="utf-8")
                    .splitlines()[1]
                    .split("\t")[6],
                    f"{x} [End]",
                )
                self.assertEqual(
                    job.ledger("second")
                    .read_text(encoding="utf-8")
                    .splitlines()[1]
                    .split("\t")[6],
                    f"{y} [End]",
                )
            for job in jobs:
                score(job)
            recovery.results(PILOT)
            report.results(PILOT)
            transfer.results(PILOT)
            self.assertIn(
                "pilot\tsecond\t",
                (OUT / "pilot.writing.tsv").read_text(encoding="utf-8"),
            )
            intervene.run(PILOT[0], attempts=1)
            trace = (OUT / "bbe-ylt.trace.txt").read_text(encoding="utf-8")
            self.assertIn("omit_link 1 0 0 0 0 ", trace)
            self.assertIn("restore_pair 0 0 1 0 1 ", trace)
            self.assertIn("omit_control 1 0 1 0 1 ", trace)


if __name__ == "__main__":
    unittest.main()
