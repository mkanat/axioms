"""Compare literal decisions after all replies have been recorded."""

from __future__ import annotations

import csv
import subprocess
import tempfile
from array import array
from collections import defaultdict
from pathlib import Path

from ai.training.prose.literal.confirm import options, tool
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.ledger import clean


def earlier_screen(folder: Path, split: str) -> Path:
    """Use the earlier test's full-article overlap screen for historical openings."""
    n = (EARLIER / "prose" / split / "pages").stat().st_size // 4
    keep = clean(split)
    marks = folder / "rows"
    with marks.open("wb") as stream:
        array("I", (int(i not in keep) for i in range(n) for _ in range(2))).tofile(
            stream
        )
    return marks


def verify(folder: Path) -> None:
    """Require totals to agree with paired gains and losses and disjoint strata."""
    totals = {}
    with (folder / "totals.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            totals[(row["scope"], row["rule"])] = row
    fields = ("n", "changed", "before", "after", "gains", "losses")
    groups: dict[tuple[str, str, str], list[int]] = defaultdict(
        lambda: [0] * len(fields)
    )
    with (folder / "paired.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            scope, objective, group = row["scope"], row["objective"], row["group"]
            if group == "all":
                before = totals[(scope, row["base"])]
                after = totals[(scope, row["trial"])]
                if (
                    before[objective] != row["before"]
                    or after[objective] != row["after"]
                    or before["n" if objective == "next" else "n6"] != row["n"]
                ):
                    raise ValueError(("Paired count disagrees", row))
            else:
                counts = groups[(scope, objective, group)]
                for i, name in enumerate(fields):
                    counts[i] += int(row[name])
    for (scope, objective, group), counts in groups.items():
        if group == "single_extra_one_site_width/three_votes":
            continue
        if groups[(scope, objective, "width_change")] != counts:
            raise ValueError(("Inconsistent strata", scope, objective, group))


def run(base: Path, split: str, *, screen: bool) -> None:
    """Write both tables in the same directory as the original choices."""
    out = base / "prose" / "literal"
    with tempfile.TemporaryDirectory(dir=out) as temp:
        folder = Path(temp)
        marks: Path | str = "none"
        if screen:
            marks = (
                earlier_screen(folder, split)
                if base == EARLIER
                else out.parent / "overlap" / (split + ".rows")
            )
        subprocess.run(
            [tool(folder, "compare"), base, split, folder, marks], check=True
        )
        verify(folder)
        for f in ("totals.tsv", "paired.tsv"):
            (folder / f).replace(out / f"{split}.{f}")


if __name__ == "__main__":
    parser = options(__doc__)
    parser.add_argument("--unscreened", action="store_true")
    args = parser.parse_args()
    run(args.base, args.split, screen=not args.unscreened)
