"""Export page and revision identifiers with optional entities for exclusion checks."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.audit import Entities
from ai.training.corpus.descriptions.build import PRIORITY, rows
from ai.training.corpus.descriptions.lookup import DEST
from ai.training.corpus.encyclopedia import SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator


def identities(split: str) -> Iterator[str]:
    """Project test IDs without reading test prose or description status."""
    if split == "test":
        for r in rows(split, metadata=True):
            yield f"{r.location.page}\t{r.location.revision}\t{r.entity or '-'}\n"
    else:
        with (DEST / f"{split}.meta").open(encoding="utf-8") as lines:
            for line in lines:
                page, revision, qid, _ = line.split("\t")
                yield f"{page}\t{revision}\t{qid}\n"


def export(split: str) -> None:
    """Publish only page, revision and entity ID or dash, in order."""
    DEST.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DEST) as folder:
        out = Path(folder) / f"{split}.entities"
        n = 0
        with out.open("w", encoding="utf-8") as target:
            for line in identities(split):
                target.write(line)
                n += 1
        out.replace(DEST / out.name)
        print(split, n, "metadata entries")


def overlap(folder: Path) -> dict[str, dict[str, int]]:
    """Count page assignments that must be withheld, using identifiers alone."""
    protected: dict[str, str] = {}
    result: dict[str, dict[str, int]] = {}
    for split in PRIORITY:
        counts: Counter[str] = Counter()
        ids = Entities()
        with (folder / f"{split}.entities").open(encoding="utf-8") as stream:
            for line in stream:
                _, _, key = line.rstrip("\n").split("\t")
                counts["pages"] += 1
                if key == "-":
                    counts["missing"] += 1
                    continue
                if ids.add(key):
                    counts["within_repeat"] += 1
                else:
                    counts["distinct"] += 1
                if (earlier := protected.get(key)) and earlier != split:
                    counts["held_for_" + earlier] += 1
                if split != "train":
                    protected.setdefault(key, split)
        result[split] = dict(counts)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=(*SPLITS, "overlap"))
    selected = parser.parse_args().split
    if selected == "overlap":
        text = json.dumps(overlap(DEST), sort_keys=True, indent=2)
        (DEST / "overlap.json").write_text(text + "\n", encoding="utf-8")
        print(text)
    else:
        export(selected)
