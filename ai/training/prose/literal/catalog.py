"""Prepare exact counts for all common training endings, without held-out prompts."""

from __future__ import annotations

import argparse
import filecmp
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.confirm import tool
from ai.training.prose.literal.prior import EARLIER


def prepare(base: Path, minimum: int, workers: int, *, check: bool) -> None:
    """Publish a complete index or compare all three tables with a previous build."""
    out = base / "prose" / "literal"
    out.mkdir(parents=True, exist_ok=True)
    catalog = out / "catalog"
    if not 2 <= minimum < 2**32 or not 1 <= workers <= 4:
        raise ValueError("Use a 32-bit count of at least two and 1 to 4 workers")
    if check != catalog.exists():
        raise ValueError("Use --check exactly when the catalog already exists")
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        stage = folder / "prepared"
        stage.mkdir()
        subprocess.run(
            [tool(folder, "catalog"), base, stage, str(workers), str(minimum)],
            check=True,
        )
        if check:
            for name in ("info", "entries", "sites"):
                if not filecmp.cmp(catalog / name, stage / name, shallow=False):
                    raise ValueError(("Different catalog", name))
                print(name, (stage / name).stat().st_size, "bytes matched")
        else:
            stage.rename(catalog)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    which = parser.add_mutually_exclusive_group()
    which.add_argument(
        "--pilot", action="store_const", dest="base", const=ROOT / "prose" / "pilot"
    )
    which.add_argument("--earlier", action="store_const", dest="base", const=EARLIER)
    parser.set_defaults(base=ROOT)
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    parser.add_argument("--minimum", type=int, default=1024)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prepare(args.base, args.minimum, args.workers, check=args.check)
