"""Verify description edits against complete words and audit disjoint page entities."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.lookup import DEST, Descriptions
from ai.training.corpus.encyclopedia import SPLITS

if TYPE_CHECKING:
    from pathlib import Path
    from typing import TextIO


def removed_part(old: str, new: str) -> str:
    """Recover the discarded portion without using the extraction routine."""
    if not new or not old:
        raise ValueError("Need both texts")
    if old.startswith(new + " "):
        discard = old[len(new) + 1 :]
    elif old.endswith(" " + new):
        discard = old[: -len(new) - 1]
    else:
        raise ValueError("Retained text must be a complete continuous margin")
    if not discard.startswith(". mw-parser-output ") or not discard.endswith(" }"):
        raise ValueError("Inexact CSS boundaries")
    stack = []
    for piece in discard.split():
        if piece == "{":
            stack.append(False)
        elif piece == ":" and stack:
            stack[-1] = True
        elif piece == "}":
            if not stack or not stack.pop():
                raise ValueError("Unmatched brace or empty CSS declaration")
            if stack:
                stack[-1] = True
    if stack or " { " not in discard or " : " not in discard:
        raise ValueError("Unbalanced or empty CSS")
    return discard


def check(raw: str, cleaned: str, before: str, after: str) -> str | None:
    """Require every nonempty cleaned output to have a source witness."""
    if bool(raw) != (before == "present") or bool(cleaned) != (
        after in {"present", "cleaned"}
    ):
        raise ValueError("Wrong presence flag")
    if raw == cleaned:
        if before != after:
            raise ValueError("Changed status with identical text")
    elif after == "cleaned":
        return removed_part(raw, cleaned)
    elif after != "removed":
        raise ValueError("Missing change record")
    return None


class Entities:
    """Count known IDs once, including entities of pages without prose."""

    def __init__(self) -> None:
        """Allocate one bit per entity number encountered."""
        self.bits = bytearray()

    def add(self, key: str) -> bool:
        """Return whether the ID was already observed. A missing ID never matches."""
        if key == "-":
            return False
        if key[:1] != "Q" or not key[1:].isascii() or not key[1:].isdigit():
            raise ValueError("Malformed entity identifier")
        n = int(key[1:])
        if not 0 < n < 2**31:
            raise ValueError("Unexpected identifier range")
        i, low = divmod(n, 8)
        if i >= len(self.bits):
            self.bits.extend(bytes(i + 1 - len(self.bits)))
        bit = 1 << low
        previous = bool(self.bits[i] & bit)
        self.bits[i] |= bit
        return previous


def held(split: str, folder: Path) -> set[str]:
    """Consult the separately exported identifiers only."""
    known: set[str] = set()
    for other in SPLITS[SPLITS.index(split) + 1 :]:
        with (folder / f"{other}.entities").open(encoding="utf-8") as rows:
            known.update(line.strip().split("\t")[2] for line in rows)
    known.discard("-")
    return known


def suspect(label: str) -> bool:
    """Reject surviving markup independently of the filter."""
    folded = label.casefold()
    return any(
        k in folded
        for k in (
            "mw-parser-output",
            "{",
            "}",
            "skin-minerva",
            "infobox-subbox",
            "<",
            ">",
            "\\",
            "! important",
        )
    )


def audit(split: str, folder: Path = DEST) -> Counter[str]:
    """Rejoin row metadata and check the whole byte-offset reader."""
    protected = held(split, folder)
    entities = Entities()
    styles: set[str] = set()
    stats: Counter[str] = Counter()
    with ExitStack() as stack:

        def records(ext: str) -> TextIO:
            return stack.enter_context(
                (folder / f"{split}.{ext}").open(encoding="utf-8")
            )

        indexed = stack.enter_context(Descriptions(split, folder))
        streams = zip(
            range(len(indexed)),
            records("meta"),
            records("entities"),
            records("txt"),
            records("clean.meta"),
            records("clean.txt"),
            strict=True,
        )
        for ordinal, source, ids, raw, audit_line, clean in streams:
            triple, _, original = source.strip().rpartition("\t")
            prefix, _, final = audit_line.strip().rpartition("\t")
            if triple != prefix or triple != ids.strip():
                raise ValueError(f"Different article or entity in row {ordinal}")
            qid = triple.rsplit("\t", 1)[-1]
            if (qid in protected) != (final == "held"):
                raise ValueError(f"Wrong protection status on row {ordinal}")
            stats["repeated_qid"] += entities.add(qid)
            stats["no_qid"] += qid == "-"
            old = raw.removesuffix("\n")
            label = clean.removesuffix("\n")
            if label != indexed.text(ordinal):
                raise ValueError(f"Bad offset on row {ordinal}")
            if suspect(label):
                raise ValueError(f"Unexpected markup on row {ordinal}")
            css = check(old, label, original, final)
            if css:
                styles.add(css)
                stats["tokens_stripped"] += css.count(" ") + 1
            if final == "removed":
                stats["tokens_blank"] += old.count(" ") + 1
            stats[final] += 1
            stats["words"] += label.count(" ") + bool(label)
            stats["raw"] += old.count(" ") + bool(old)
            stats["pages"] += 1
    if (
        stats["words"] + stats["tokens_stripped"] + stats["tokens_blank"]
        != stats["raw"]
    ):
        raise ValueError("Inconsistent token accounting")
    stats["style_variants"] = len(styles)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    selected = parser.parse_args().split
    result = audit(selected)
    (DEST / f"{selected}.audit.json").write_text(
        json.dumps(result, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(selected, dict(result))
