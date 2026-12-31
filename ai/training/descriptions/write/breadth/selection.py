"""Copy the frozen development choices without changing any primary ledger."""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.write.channel import Trial
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import digest, publish


def methods(mode: str) -> dict[str, str]:
    """Return public names and the corresponding additive study rules."""
    choices = Path(__file__).with_name("choices.tsv")
    with choices.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row.pop("mode") == mode:
                return row
    raise ValueError(mode)


def winner(base: Path, mode: str) -> str:
    """Check that the stored choice followed the development tie rule."""
    with (base / "breadth" / f"dev.{mode}.scores.tsv").open(encoding="utf-8") as f:
        ranks = (
            (-int(r["exact"]), -int(r["next"]), r["rule"])
            for r in csv.DictReader(f, delimiter="\t")
            if r["group"] == "pairs"
        )
        return min(ranks)[2]


def seal(base: Path, trial: Trial) -> None:
    """Use only already issued replies with the exact sealed digests."""
    split, mode = trial
    folder = base / "breadth"
    chosen = methods(mode)
    if split == "dev" and chosen["selected"] != winner(base, mode):
        raise ValueError("Development ranking differs")
    lines = (folder / f"{split}.{mode}.sha256").read_text(encoding="utf-8").splitlines()
    with TemporaryDirectory(dir=base) as name:
        tmp = Path(name)
        for alias, rule in chosen.items():
            source = folder / f"{split}.{rule}.{mode}.tsv"
            out = tmp / f"{split}.{alias}.{mode}.tsv"
            shutil.copyfile(source, out)
            if f"{digest(out)}  {source}" not in lines:
                raise ValueError(f"Unsealed source for {alias}")
        publish(base, tmp, f"{split}.selected.{mode}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("blank", "prefix"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    seal(root(pilot=False), Trial(args.split, args.mode))
