"""Reproduce the independent audit and the fixed order controls from filed decisions."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.collect import Corpus
from ai.training.prose.joint.check.count import Counts
from ai.training.prose.joint.check.mirror import report as reflect

if TYPE_CHECKING:
    from typing import TextIO


def invoke(stream: TextIO, action: str, *args: str) -> None:
    """Bound memory by running each stage separately."""
    module = f"ai.training.prose.joint.check.{action}"
    if action not in {"hold", "orders"} or args[-1] != "issue":
        print(f"[{action}]", file=stream, flush=True)
    command = [sys.executable, "-m", module, *args]
    if action == "challenge":
        lines = subprocess.check_output(command, text=True).splitlines()
        checks = [line for line in lines if " decoys," in line]
        if len(checks) != 2:
            raise ValueError("Expected two challenges")
        print(*checks, sep="\n", file=stream, flush=True)
    else:
        subprocess.run(command, stdout=stream, check=True)


def references(data: Corpus, directory: Path) -> None:
    """Check the split-specific review tables, or their original development locations."""
    for suffix in ("report", "simple"):
        current = data.ledger / f"{data.split}.{suffix}.tsv"
        if current.exists():
            shutil.copyfile(current, directory / "report")
            shutil.copyfile(
                data.ledger / f"{data.split}.pages.tsv", directory / "pages"
            )
            data.stats = directory
            break
    for path in ("report", "pages"):
        if not (data.stats / path).is_file():
            raise FileNotFoundError(f"Run joint.review to supply {path}")


def compare(data: Corpus, stream: TextIO) -> None:
    """Read the supplied reports and recount development and test decisions."""
    with redirect_stdout(stream):
        print("[count]")
        audit = Counts(data)
        audit.broad()
        audit.edits()
        audit.compare()
        del audit
        print("[mirror]")
        reflect(data)
        stream.flush()


def run(name: str) -> None:
    """Run all scans and checks, leaving reports under ignored scratch only."""
    data = Corpus(name)
    with TemporaryDirectory(dir=data.work) as folder:
        temporary = Path(folder)
        references(data, temporary)
        report = temporary / "report.txt"
        with report.open("w", encoding="utf-8") as stream:
            if name == "pilot":
                invoke(stream, "replay")
                invoke(stream, "challenge")
            invoke(stream, "collect", name)
            invoke(stream, "sample", name)
            for stage in ("hold", "orders"):
                invoke(stream, stage, name, "issue")
            compare(data, stream)
            for stage in ("hold", "orders"):
                invoke(stream, stage, name, "report")
            invoke(stream, "comparable", name)
        report.replace(data.work / "report.txt")
    print(data.work / "report.txt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    run(parser.parse_args().dataset)
