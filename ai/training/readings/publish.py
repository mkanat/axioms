"""Extract compact tables from the frozen run. Never modify decisions or scores."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.readings.corpus import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
MAIN = {
    "words",
    "shared",
    "near",
    "near-chance",
    "near-words",
    "signed",
    "side",
    "exact",
    "mirror",
    "exact-mirror",
    "opposite",
    "side-opposite",
    "expected",
    "distant_site",
    "next_site",
    "near_size",
    "first",
    "fresh",
    "paragraph_w",
    "article_w",
}


def assignment(seed: int, line: str) -> bool:
    """Include every primary two-sided comparison, and selected sensitivity checks."""
    cohort, view, group, rule = line.split("\t")[:4]
    if seed:
        return (
            group in {"all", "disjoint", "strict"}
            and view == "both"
            and rule in (MAIN if cohort == "all" else {"near", "words"})
        )
    if view != "both":
        return rule in {"words", "near", "shared", "exact"}
    if group in {"all", "disjoint"}:
        return True
    return rule == "near" or (
        cohort == "all" and rule in {"shared", "words", "fresh", "paragraph_w"}
    )


def next_mass(line: str) -> bool:
    """Retain the main partner, truth and swapped comparisons for both views."""
    cohort, _, group, rule = line.split("\t")[:4]
    if cohort == "all" and group == "all":
        return True
    if group == "all":
        return "." not in rule or any(
            tag in rule for tag in (".near", ".closest", ".true", ".wrong")
        )
    return cohort == "all" and rule in {
        "pool",
        "solo",
        "run",
        "focused",
        "joint.near",
        "combined.near",
        "reciprocal.near",
        "tied.near",
        "reciprocal.true",
        "reciprocal.wrong",
    }


def assignment_table() -> Iterator[str]:
    """Report each draw separately, including the two sensitivity draws."""
    for split in ("dev", "test"):
        for seed in range(3):
            with (OUT / f"{split}.{seed}.report").open(encoding="ascii") as f:
                columns = next(f)
                if split == "dev" and seed == 0:
                    yield "split\tdraw\t" + columns
                for line in f:
                    if assignment(seed, line):
                        yield f"{split}\t{seed}\t" + line


def writing_table() -> Iterator[str]:
    """Separate the link-selected and unrestricted prose uses."""
    for split in ("dev", "test"):
        for source, suffix in (("linked", ""), ("prose", ".prose")):
            with (OUT / f"{split}.0{suffix}.writing").open(encoding="ascii") as f:
                columns = next(f)
                if split == "dev" and not suffix:
                    yield "split\tsource\t" + columns
                for line in f:
                    if next_mass(line):
                        yield f"{split}\t{source}\t" + line


def hashes() -> Iterator[str]:
    """Identify all full score tables, selections and blind outputs in scratch space."""
    for split in ("dev", "test"):
        for suffix in ("0", "0.prose", "1", "2"):
            paths = ["text", "choices", "support", "partners", "views"]
            paths += ["positions"] if suffix == "0.prose" else ["keys", "report"]
            if suffix.startswith("0"):
                paths += ["next", "writing"]
            if suffix == "0":
                paths.append("other")
            for extension in paths:
                path = OUT / f"{split}.{suffix}.{extension}"
                with path.open("rb") as f:
                    yield f"{hashlib.file_digest(f, 'sha256').hexdigest()}  {path}\n"


if __name__ == "__main__":
    for filename, rows in (
        ("assignments.tsv", assignment_table()),
        ("writing.tsv", writing_table()),
        ("outputs.sha256", hashes()),
    ):
        (HERE / filename).write_text("".join(rows), encoding="ascii")
