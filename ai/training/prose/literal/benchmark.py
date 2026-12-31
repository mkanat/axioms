"""Time custom prompts, checking all claims, witnesses and control choices."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.literal.confirm import options, tool


def run(base: Path, split: str, step: int, repeats: int, *, plain: bool) -> None:
    """Use one reader per process, preserving its state across repeated passes."""
    if not (0 < step < 2**32 and 0 < repeats < 2**32 - 1):
        raise ValueError("Expected positive 32-bit steps and pass counts")
    name = "plain" if plain else "live"
    with tempfile.TemporaryDirectory(dir=base / "prose" / "literal") as temp:
        exe = tool(Path(temp), "benchmark")
        subprocess.run([exe, base, split, str(step), str(repeats), name], check=True)


if __name__ == "__main__":
    parser = options(__doc__)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--plain", action="store_true")
    args = parser.parse_args()
    run(args.base, args.split, args.step, args.repeats, plain=args.plain)
