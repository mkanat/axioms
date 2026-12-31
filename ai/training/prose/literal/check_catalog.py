"""Exercise both sides of every common-ending threshold on the whole pilot."""

from __future__ import annotations

import filecmp
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.confirm import tool
from ai.training.prose.literal.write import OUTPUTS


def check_workers(build: Path, base: Path, catalog: Path, minimum: int) -> None:
    """Check that a change of workers preserves all bytes and offsets."""
    other = base / "single"
    other.mkdir()
    subprocess.run([build, base, other, "1", str(minimum)], check=True)
    for name in ("entries", "sites", "info"):
        if not filecmp.cmp(catalog / name, other / name, shallow=False):
            raise ValueError(("Worker-dependent catalog", name))


def check(pilot: Path) -> None:
    """Use temporary indexes over identical training positions and pilot ledgers."""
    out = pilot / "prose" / "literal"
    with tempfile.TemporaryDirectory(dir=out) as temp:
        base = Path(temp)
        folder = base / "prose" / "literal"
        folder.mkdir(parents=True)
        for path in ("links", "prose/train", "prose/dev"):
            (base / path).symlink_to((pilot / path).resolve(), target_is_directory=True)
        for suffix in (*OUTPUTS, "extra", "ties"):
            name = "dev." + suffix
            (folder / name).symlink_to((out / name).resolve())
        build = tool(base, "catalog")
        replay = tool(base, "benchmark")
        for minimum in (2, 3, 7, 8, 32, 128, 256, 257, 512, 1024, 9_999_999):
            with tempfile.TemporaryDirectory(dir=folder) as stage:
                catalog = folder / "catalog"
                catalog.symlink_to(Path(stage).resolve(), target_is_directory=True)
                subprocess.run([build, base, catalog, "2", str(minimum)], check=True)
                if minimum == 8:
                    check_workers(build, base, catalog, minimum)
                subprocess.run([replay, base, "dev", "1", "1", "live"], check=True)
                catalog.unlink()
            print("Matched every prompt with threshold", minimum, flush=True)


if __name__ == "__main__":
    check(ROOT / "prose" / "pilot")
