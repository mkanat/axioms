"""Transport the prose writers using a separate working directory for PG-19."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.books.prepare import BASE, prepare
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.overlap.run import query
from ai.training.prose.overlap.run import run as overlap
from ai.training.prose.returns.report import emit
from ai.training.prose.returns.run import find, here, index, vote
from ai.training.prose.run import compile_program

STEPS = ("prepare", "index", "memory", "literal", "return", "issue", "screen", "judge")


def work(base: Path) -> Path:
    """Put the experimental files beneath the same scratch root as the ballots."""
    output = base / "prose" / "books"
    output.mkdir(parents=True, exist_ok=True)
    return output


def execute(base: Path, split: str, step: str, *, verify: bool = False) -> None:
    """Publish only after a successful pass, reusing all common writing code."""
    folder = work(base)
    with TemporaryDirectory(dir=folder) as tmp:
        pending = Path(tmp)
        if step == "index":
            here(base)
            index(base)
        elif step == "literal":
            # Up to 164 million sites for a single vote in this corpus.
            generate(compile_writer(pending), base, split, 1)
        elif step == "return":
            find(base, split, "one", 2)
            vote(base, split, "one")
            emit(base, split, "one")
        elif step == "screen":
            overlap(split, base)
            questions = folder / f"{split}.questions"
            answers = folder / f"{split}.matches"
            if questions.stat().st_size:
                query(questions, answers, base)
            else:
                answers.write_bytes(b"")
        elif step in {"memory", "issue", "judge"}:
            binary = compile_program(f"books/{step}", base)
            args = (
                [pending, str(int(verify))] if step == "memory" else [folder, pending]
            )
            result = subprocess.run(
                [binary, base, split, *args],
                check=True,
                text=True,
                stdout=subprocess.PIPE,
            )
            if step == "judge":
                origin = compile_program("books/origin", base)
                subprocess.run([origin, base, split, folder, pending], check=True)
            if step == "issue":
                (pending / f"{split}.selection").write_text(
                    result.stdout, encoding="ascii"
                )
            for item in sorted(pending.glob(f"{split}.*")):
                item.replace(folder / item.name)
        else:
            raise ValueError("Unknown step")


def main() -> None:
    """Run one independent stage with the complete data."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["train", "dev", "test"])
    parser.add_argument("step", choices=STEPS)
    args = parser.parse_args()
    if args.step == "prepare":
        prepare(args.split)
    elif (args.split == "train") != (args.step == "index"):
        parser.error("Index training once and use dev or test for the writing steps")
    else:
        execute(BASE, args.split, args.step)


if __name__ == "__main__":
    main()
