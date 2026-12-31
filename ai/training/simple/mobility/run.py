"""Issue ordinary-only forecasts, validate the ledgers, or score one named cohort."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from ai.training.simple.mobility import (
    admit,
    changes,
    combined,
    concentration,
    direct,
    local,
    majority,
    positions,
    rankings,
    rivals,
    touching,
)
from ai.training.simple.mobility.train import OUT


def verify(manifest: Path) -> None:
    """Compare the published file contents and paths before looking at an answer."""
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        with Path(name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Changed {name}")


def frozen(split: str, *, different: bool) -> None:
    """Check every sealed prediction, including the auxiliary articles."""
    _, path = positions.addresses(split, different=different)
    for ending in (".sha256", ".rivals.sha256", ".majority.sha256"):
        verify(path.with_suffix(ending))
    for ending in (".local", ".actions", ".touching"):
        verify(path.with_suffix(ending) / "written.sha256")


def issue(split: str, *, different: bool) -> None:
    """Keep the ordinary-only phase independent of any target answers."""
    source, path = positions.addresses(split, different=different)
    program = positions.compile_reader(OUT)
    dictionary = OUT / "exchanges.tsv"
    positions.issue(program, OUT, dictionary, (source, path))
    majority.export(path, dictionary)
    admit.issue(split, different=different)
    local.issue(split, different=different)
    touching.make(split, different=different)
    positions.issue(
        program, OUT, dictionary, (source, path.with_suffix(".rivals.bin")), rivals=True
    )
    frozen(split, different=different)


def score(split: str, *, different: bool) -> None:
    """Use both editions only after the complete ordinary prediction phase."""
    frozen(split, different=different)
    rankings.assess(split, different=different)
    rivals.assess(split, different=different)
    changes.evaluate(split, different=different)
    concentration.evaluate(split, different=different)
    combined.evaluate(split, different=different)
    local.score(split, different=different)


def main() -> None:
    """Require an explicit operation and partition for each run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "verify", "audit", "score"))
    parser.add_argument("split", choices=positions.FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    if args.action == "issue":
        issue(args.split, different=args.different)
    elif args.action == "verify":
        frozen(args.split, different=args.different)
    elif args.action == "audit":
        direct.audit(args.split, different=args.different, step=113)
    else:
        score(args.split, different=args.different)


if __name__ == "__main__":
    main()
