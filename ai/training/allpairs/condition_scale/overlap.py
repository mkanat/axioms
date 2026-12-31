"""Post-hoc sensitivity to duplicated paragraphs and the published revision rule."""

from __future__ import annotations

import hashlib
from array import array
from dataclasses import replace
from typing import TYPE_CHECKING

from ai.training.allpairs.condition.run import read
from ai.training.allpairs.condition.score import paired

from .prepare import HOME, LIMIT, SIZES, TMP, articles, window
from .run import seal
from .score import cases

if TYPE_CHECKING:
    from ai.training.allpairs.condition.score import Case


def digest(row: list[str]) -> bytes:
    """Compare hash values of entire casefolded token sequences."""
    return hashlib.sha256(" ".join(row).encode()).digest()


def repeats() -> dict[str, set[str]]:
    """Find copies of the target and all eight preceding tokens in the index."""
    prompts = read(TMP / "prompts")
    wanted: dict[tuple[int, ...], list[tuple[str, tuple[int, ...]]]] = {}
    for i, line in enumerate(read(TMP / "gold")):
        name, code = line.split()
        clues = list(map(int, prompts[2 * i].split()[2::2]))
        left = clues[::2][::-1]
        right = clues[1::2]
        wanted.setdefault((*left, int(code)), []).append((name, tuple(right)))
    prefix: set[str] = set()
    both: set[str] = set()
    with (TMP / "train.bin").open("rb") as source:
        remaining = int(read(TMP / "sizes")[-1].split()[1])
        while remaining:
            header = array("i")
            header.fromfile(source, 2)
            _, n = header
            data = array("i")
            data.fromfile(source, n)
            row = data.tolist()
            for j in range(8, n):
                if row[j] <= 0:
                    continue
                matches = wanted.get(tuple(row[j - 8 : j + 1]))
                if not matches:
                    continue
                for name, right in matches:
                    prefix.add(name)
                    if tuple(row[j + 1 : j + 9]) == right:
                        both.add(name)
            remaining -= n
    return {"nine": prefix, "seventeen": both}


def exclusions() -> dict[str, set[str]]:
    """Use the largest training index to define exclusions for all sizes."""
    seen: set[bytes] = set()
    excluded: dict[str, set[str]] = {
        "none": set(),
        "paragraph": set(),
        "article": set(),
    }
    for split in ("train", "test"):
        for doc, (name, source) in enumerate(articles(split), 1):
            if split == "train" and doc <= LIMIT:
                seen.update(map(digest, source))
                continue
            rows = list(source)
            matches = [digest(row) in seen for row in rows]
            if not any(matches):
                continue
            excluded["article"].add(name)
            eligible = [
                sum(row[i].isalpha() for i in range(8, len(row) - 8)) for row in rows
            ]
            if not sum(eligible):
                continue
            pick = int.from_bytes(hashlib.sha256(name.encode()).digest(), "big") % sum(
                eligible
            )
            for row, n, duplicate in zip(rows, eligible, matches, strict=True):
                if pick < n:
                    i = [j for j in range(8, len(row) - 8) if row[j].isalpha()][pick]
                    if row[i - 8 : i + 9] != window(name, iter(rows)):
                        raise ValueError("Changed selection")
                    if duplicate:
                        excluded["paragraph"].add(name)
                    break
                pick -= n
    excluded.update(repeats())
    return excluded


def comparisons(items: list[Case]) -> list[int]:
    """Revise one-level predictions only where they already speak."""
    revised = [
        replace(c, prompt=replace(c.prompt, full=c.prompt.full if c.prompt.one else 0))
        for c in items
    ]
    full = paired(items, "full", "near")
    one = paired(items, "one", "near")
    deep = paired(items, "full", "one")
    revise = paired(revised, "full", "one")
    check = paired(revised, "full", "near")
    return [
        len(items),
        full[3] - full[5] + full[6],
        one[3],
        full[3],
        full[1],
        full[2],
        sum(len(c.prompt.decisive) > 1 for c in items),
        *full[5:7],
        *deep[5:7],
        revise[3],
        *revise[4:7],
        *check[5:7],
    ]


def run() -> None:
    """Report all panels, including the unfiltered reference."""
    if seal() != (HOME / "forecast.sha256").read_text():
        raise ValueError("Changed forecasts")
    excluded = exclusions()
    rows = [
        "size panel view exclude n near one full spoke direct conflict full_near_win full_near_loss full_one_win full_one_loss revised reversals revised_one_win revised_one_loss revised_near_win revised_near_loss"
    ]
    for size, line in zip(SIZES, read(TMP / "sizes"), strict=True):
        for (panel, view), items in cases(size, int(line.split()[-1])).items():
            for group, names in excluded.items():
                values = comparisons([c for c in items if c.document not in names])
                rows.append(
                    f"{size} {panel} {view} {group} " + " ".join(map(str, values))
                )
    (HOME / "overlap.tsv").write_text("\n".join(rows).replace(" ", "\t") + "\n")


if __name__ == "__main__":
    run()
