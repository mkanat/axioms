"""Issue the training-supported choices before opening any scoring files."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.run import stamp
from ai.training.prose.prepare import DATA
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from collections.abc import Iterable

NAME = "free/echo/force"


def workspace(split: str, *, pilot: bool) -> Path:
    """Reserve distinct small, development and test outputs."""
    if split not in {"dev", "test"} or (pilot and split != "dev"):
        raise ValueError("Invalid split")
    return DATA / NAME / ("pilot" if pilot else split)


def verify(root: Path, label: str, names: Iterable[str]) -> None:
    """Require exactly the specified paths and digests."""
    pending = {root / n for n in names}
    for record in (root / f"{label}.sha256").read_text(encoding="ascii").splitlines():
        digest, key = record.split("  ", 1)
        p = Path(key)
        pending.remove(p)
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError((key, "changed"))
    if pending:
        raise ValueError(("Missing digest", pending))


def votes(split: str, *, pilot: bool) -> dict[str, Path]:
    """Read the same ordinary replies and literal comparison as Combined."""
    parent = home(pilot=pilot) / "prose"
    article = DATA / "history" / "pilot" if pilot else parent / "history"
    key = "short" if pilot else "strong"
    inputs = {"prior": parent / "combined" / f"{split}.prior"}
    for tag, history in (("six", "sixchange"), ("next", "change")):
        inputs[f"combined.{tag}"] = parent / "combined" / f"{split}.{tag}"
        inputs[f"history.{tag}"] = article / f"{split}.{history}"
        inputs[f"strong.{tag}"] = parent / "literal" / f"{split}.{key}_{tag}"
    return inputs


def issue(split: str, *, pilot: bool) -> None:
    """State each question independently of the training answers and ordinary votes."""
    folder = workspace(split, pilot=pilot)
    folder.mkdir(parents=True, exist_ok=True)
    text = home(pilot=pilot) / "prose" / split / "text"
    cache = folder.parent.parent / "natural" / folder.name / "cache"
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        questions = compile_program(NAME + "/questions")
        subprocess.run([questions, text, stage / "questions"], check=True)
        verify(cache, "cache", ("questions", "answers", "sites"))
        source = votes(split, pilot=pilot)
        ballot = stage / "ordinary"
        ballot.mkdir()
        for k, v in source.items():
            (ballot / k).symlink_to(v.resolve(strict=True))
        writer = compile_program(NAME + "/issue")
        subprocess.run(
            [writer, stage / "questions", cache, ballot, stage / "trials"], check=True
        )
        stamp([text, cache / "cache.sha256", *source.values()], stage / "inputs.sha256")
        issued = [
            (stage / p).replace(folder / p)
            for p in ("questions", "trials", "inputs.sha256")
        ]
        stamp(issued, stage / "issued.sha256")
        (stage / "issued.sha256").replace(folder / "issued.sha256")


def checked(split: str, *, pilot: bool) -> Path:
    """Check all issued rows and the input manifest before measurement."""
    folder = workspace(split, pilot=pilot)
    verify(folder, "issued", ("questions", "trials", "inputs.sha256"))
    return folder


def main() -> None:
    """Use the small development rehearsal with --pilot."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    issue(args.split, pilot=args.pilot)


if __name__ == "__main__":
    main()
