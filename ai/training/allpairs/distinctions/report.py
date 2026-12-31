"""Summarize where a stronger occurrence requirement eliminates a possibility."""

from __future__ import annotations

import hashlib
import operator
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING

from .prepare import HOME, TASKS, WORK

if TYPE_CHECKING:
    from pathlib import Path

VIEWS = ("pooled", "sides", "joint")
COLUMNS = (
    "n",
    "answers",
    "empty",
    "sole_correct",
    "sole_wrong",
    "multiple",
    "retains",
    "extra_over_joint",
    "narrows",
    "loses_actual",
    "pooled_only",
    "joint_only",
    "both_directions",
)


def classify(group: Counter[str], row: list[int], v: int) -> None:
    """Count outcomes and paired changes on the same query."""
    n, ok = row[3 + 2 * v : 5 + 2 * v]
    same, hit = row[7:9]
    if not 0 <= hit <= ok <= 1 or same > n or ok > n or hit > same:
        raise ValueError("Impossible intersection")
    group["n"] += 1
    group["answers"] += n
    group["empty"] += n == 0
    group["sole_correct"] += n == ok == 1
    group["sole_wrong"] += n == 1 and not ok
    group["multiple"] += n > 1
    group["retains"] += ok
    group["narrows"] += same < n
    group["loses_actual"] += ok > hit
    group["extra_over_joint"] += n - same
    if not v:
        group["pooled_only"] += row[9] > 0
        group["joint_only"] += row[10] > 0
        group["both_directions"] += min(row[9:]) > 0


def report(path: Path, levels: int) -> list[str]:
    """Summarize all cases, same-scale ambiguity and the fixed panel."""
    groups: dict[tuple[str, int, int, int], Counter[str]] = defaultdict(Counter)
    last = -1
    with path.open(encoding="utf-8") as source:
        records = (list(map(int, line.split())) for line in source)
        for page, lines in groupby(records, key=operator.itemgetter(0)):
            batch = list(lines)
            if page <= last or len(batch) != levels * 5:
                raise ValueError("Repeated or incomplete page")
            last = page
            for i, row in enumerate(batch):
                if len(row) != 11 or tuple(row[1:3]) != divmod(i, 5):
                    raise ValueError("Unexpected cell")
                s, k = divmod(i, 5)
                if s and any(
                    a < b for a, b in zip(row[3:9], batch[i - 5][3:9], strict=True)
                ):
                    raise ValueError("Shrinking with more evidence")
                if k and any(
                    a > b for a, b in zip(row[3:9], batch[i - 1][3:9], strict=True)
                ):
                    raise ValueError("Growing with more constraints")
                if k and row[3] - row[9] != batch[i - 1][7] - row[10]:
                    raise ValueError("Inconsistent cross-depth comparison")
                if not k and not (row[3:5] == row[5:7] == row[7:9]):
                    raise ValueError("Different bare centers")
                samples = ["all"]
                if batch[s * 5][3] > 1:
                    samples.append("ambiguous")
                if batch[0][3] > 1:
                    samples.append("fixed")
                for panel in samples:
                    for v in range(3):
                        classify(groups[(panel, s, k, v)], row, v)
    return [
        "\t".join([p, str(s), str(k), VIEWS[v], *(str(counts[c]) for c in COLUMNS)])
        for (p, s, k, v), counts in sorted(groups.items())
    ]


def sha(path: Path) -> str:
    """Bind each table to the exact underlying data."""
    with path.open("rb") as source:
        return f"{hashlib.file_digest(source, 'sha256').hexdigest()}  {path}\n"


def save(name: str, text: str) -> None:
    """Check saved results whenever the report is regenerated."""
    dest = HOME / name
    if dest.exists() and dest.read_text(encoding="utf-8") != text:
        raise ValueError(f"Changed observations in {name}")
    dest.write_text(text, encoding="utf-8")


def main() -> None:
    """Keep small aggregate tables and checksums in the repository."""
    overall: list[str] = [
        "\t".join(("task", "sample", "scale", "depth", "view", *COLUMNS))
    ]
    sizes = ["task\tscale\tpages\trows\ttokens\tobservations"]
    files = []
    for task in TASKS:
        levels = 3 if task == "meaning" else 2
        size = WORK / f"{task}.size"
        results = WORK / f"{task}.result"
        files.extend((WORK / f"{task}.query", size, results))
        sizes.extend(
            f"{task}\t{x}" for x in size.read_text(encoding="utf-8").splitlines()
        )
        overall.extend(f"{task}\t{x}" for x in report(results, levels))
    save("sizes.tsv", "\n".join(sizes) + "\n")
    save("measurements.tsv", "\n".join(overall) + "\n")
    save("records.sha256", "".join(map(sha, files)))


if __name__ == "__main__":
    main()
