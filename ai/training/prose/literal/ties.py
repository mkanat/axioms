"""Resolve exact ties with the same replies at progressively shorter endings."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.literal.confirm import options, tool


def run(base: Path, split: str, workers: int) -> None:
    """Use only the training index and the already sealed literal observations."""
    output = base / "prose" / "literal"
    with tempfile.TemporaryDirectory(dir=output) as temp:
        folder = Path(temp)
        table = folder / "ties.out"
        subprocess.run(
            [tool(folder, "ties"), base, split, table, str(workers)], check=True
        )
        table.replace(output / f"{split}.ties")


if __name__ == "__main__":
    argparser = options(__doc__)
    argparser.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    args = argparser.parse_args()
    run(args.base, args.split, args.workers)
