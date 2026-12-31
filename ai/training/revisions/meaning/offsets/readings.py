"""Use the initial two-reader scoring protocol on the disjoint supplemental sample."""

from __future__ import annotations

import argparse
from pathlib import Path

from ai.training.revisions.meaning.offsets.inventory import DIR, SOURCE
from ai.training.revisions.meaning.readings import result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ballots", type=Path)
    args = parser.parse_args()
    names = (SOURCE / "centers").read_text(encoding="utf-8").splitlines()
    print(result(DIR / "test.panels", args.ballots, names), end="")
