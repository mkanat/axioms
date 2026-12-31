"""Show an end-to-end answer using only the projected letters of a new lead."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.run import OUT, SOURCE, discover
from ai.training.wordspaces.run import letters
from ai.training.wordspaces.stream import divide


def main() -> None:
    """Expose the intermediate division and both whole-name decisions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lead", nargs="+")
    examples = [letters(text.encode()) for text in parser.parse_args().lead]
    OUT.mkdir(parents=True, exist_ok=True)
    rules = discover(SOURCE / "train.txt")
    with TemporaryDirectory(dir=OUT) as tmp:
        source = Path(tmp) / "letters"
        result = Path(tmp) / "divisions"
        source.write_bytes(b"\n".join(examples) + b"\n")
        divide(RAW, source, result)
        for raw, row in zip(examples, result.read_bytes().splitlines(), strict=True):
            if row.replace(b" ", b"") != raw:
                raise ValueError("Changed letters")
            text = row.decode("ascii")
            guesses = rules.guess(text.split())
            print("letters", raw.decode("ascii"))
            print("inferred", text)
            for key in ("edge", "eight", "raw", "joined"):
                print(key, repr(guesses[key]))


if __name__ == "__main__":
    main()
