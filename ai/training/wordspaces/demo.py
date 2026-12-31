"""Split an unspaced prompt and suggest its next Mass from Books."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.wordspaces import run


def show(prompts: list[str], directory: Path) -> None:
    """Print each stage and all tied continuations without consulting real spaces."""
    rows: list[run.Row] = [(run.letters(prompt.encode()),) for prompt in prompts]
    if any(not row[0] for row in rows):
        raise ValueError("Each prompt needs at least one ASCII letter")
    run.prepare(run.ROOT / "books/train.txt", rows, directory)
    executable = directory / "align"
    run.build(executable)
    subprocess.run([str(executable), str(directory), "10", "11", "normal"], check=True)
    prefixes = list(run.projected(directory / "revised"))
    inventory, counts = run.contacts(run.projected(directory / "units"), prefixes)
    for first, fourth, final in zip(
        run.projected(directory / "both"),
        run.projected(directory / "repeat4"),
        prefixes,
        strict=True,
    ):
        print("Letters   ", b" ".join(first).decode())
        print("Realigned ", b" ".join(fourth).decode())
        print("Revised   ", b" ".join(final).decode())
        single, _, _, pair = run.origins(final)
        origin = pair if counts[pair] else single
        options = counts[origin] or inventory
        scope = "after " + b" ".join(origin).decode() if counts[origin] else "overall"
        print("Next      ", b" | ".join(sorted(run.winners(options))).decode())
        print("Support   ", max(options.values()), "of", options.total(), scope)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    run.WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=run.WORK) as temporary:
        show(parser.parse_args().prompt, Path(temporary))
