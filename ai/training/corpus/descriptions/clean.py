"""Separate short natural-language descriptions from embedded stylesheet text."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.build import Table
from ai.training.corpus.descriptions.lookup import DEST
from ai.training.corpus.encyclopedia import SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterable

MARKER = ". mw-parser-output"
SUSPECT = re.compile(
    r"[{}<>=|\\]|\b(?:mw-parser-output|skin-[\w-]+|infobox-[\w-]+|stylesheet|padding-left|text-align|font-weight|font-size)\b|\. skin --|@ (?:media|supports)|& (?:#|[A-Za-z]+ ;)|! important|\[ \[|\] \]",
    re.IGNORECASE,
)


def remove(text: str) -> tuple[str, str]:
    """Recover one nonempty margin only. Erase uncertain labels, without a length cutoff."""
    value = text
    reason = "unchanged"
    if MARKER in text:
        left, _, css = text.partition(MARKER)
        body, last, right = css.rpartition("}")
        left = left.strip()
        right = right.strip()
        depth = 0
        for character in body + last:
            depth += (character == "{") - (character == "}")
            if depth < 0:
                break
        if not last or depth or ":" not in body or bool(left) == bool(right):
            return "uncertain_css", ""
        value = left or right
        reason = "css_after" if left else "css_before"
    if SUSPECT.search(value) or value.count("[") != value.count("]"):
        return ("uncertain_css" if reason != "unchanged" else "markup"), ""
    return reason, value


def transform(
    directory: Path, split: str, lines: Iterable[str], metadata: Iterable[str]
) -> Counter[str]:
    """Preserve all row ordinals and keep an audit trail independent of the labels."""
    stats: Counter[str] = Counter()
    with ExitStack() as stack:
        result = Table(stack, directory / f"{split}.clean")
        out = stack.enter_context(
            (directory / f"{split}.clean.meta").open("w", encoding="utf-8")
        )
        for row, record in zip(lines, metadata, strict=True):
            raw = row.removesuffix("\n")
            start, _, status = record.rstrip("\n").rpartition("\t")
            if bool(raw) != (status == "present"):
                raise ValueError("Nonmatching metadata")
            if raw:
                reason, text = remove(raw)
                stats[reason] += 1
                if text != raw:
                    status = "cleaned" if text else "removed"
                if text:
                    length = text.count(" ") + 1
                    stats["tokens"] += length
                    stats["available"] += 1
                    stats["maximum"] = max(stats["maximum"], length)
            else:
                text = ""
            out.write(f"{start}\t{status}\n")
            result.add(text.encode() + b"\n")
            stats["pages"] += 1
    return stats


def clean(split: str) -> None:
    """Publish the usable description stream and its audit counts."""
    with (
        TemporaryDirectory(dir=DEST) as work,
        (DEST / f"{split}.txt").open(encoding="utf-8") as labels,
        (DEST / f"{split}.meta").open(encoding="utf-8") as records,
    ):
        folder = Path(work)
        stats = transform(folder, split, labels, records)
        (folder / f"{split}.clean.json").write_text(
            json.dumps(stats, sort_keys=True) + "\n", encoding="utf-8"
        )
        for output in sorted(folder.iterdir()):
            output.replace(DEST / output.name)
        print(split, dict(stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    clean(parser.parse_args().split)
