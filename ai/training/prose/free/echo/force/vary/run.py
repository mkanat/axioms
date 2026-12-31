"""Ask which alternatives occupy a returning Collection's final positions."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.force.run import NAME, checked, verify
from ai.training.prose.run import compile_program


def issue(split: str, *, pilot: bool) -> None:
    """Keep the training placements and original questions in separate inputs."""
    folder = checked(split, pilot=pilot)
    target = folder / "vary"
    verify(target, "packed", ("witnesses",))
    with TemporaryDirectory(dir=target) as temp:
        stage = Path(temp)
        writer = compile_program(NAME + "/vary/issue")
        subprocess.run(
            [writer, folder, target / "witnesses", stage / "choices"], check=True
        )
        answer = (stage / "choices").replace(target / "choices")
        stamp([target / "packed.sha256", answer], stage / "issued.sha256")
        (stage / "issued.sha256").replace(target / "issued.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    issue(args.split, pilot=args.pilot)
