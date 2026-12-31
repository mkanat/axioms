"""Check the subgroup tags and ballot winners, reading ordinary training lines."""

from __future__ import annotations

from collections import Counter
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.reading.replay.sample import require

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.checks.reading.replay.sample import Sample

# The article ordinal is the dictionary key. Remaining fields start with the training ordinal.
type Witness = tuple[int, ...]


def _replacement(w: Witness, answer: str, prompt: list[str]) -> str:
    source = answer.split()
    rewritten: list[str] = []
    consumed = 0
    for x, _, d, new, old, _, _ in batched(w[7:], 7):
        require(consumed <= d < d + old <= len(source), "Invalid description offsets")
        require(0 <= x < x + new <= len(prompt), "Invalid paragraph offsets")
        rewritten.extend(source[consumed:d])
        rewritten.extend(prompt[x : x + new])
        consumed = d + old
    return " ".join([*rewritten, *source[consumed:]])


def _winner(votes: list[str]) -> int:
    # max retains the earliest eligible witness in the event of a tie.
    total = Counter(votes)
    return max(range(len(votes)), key=lambda i: total[votes[i]])


def _widest(base: Path, split: str, sample: Sample) -> dict[int, list[Witness]]:
    sites: dict[int, list[Witness]] = {i: [] for i in sample}
    wanted = {str(i).encode() for i in sample}
    with (base / "write" / f"{split}.evidence.tsv").open("rb") as stream:
        for line in stream:
            key, _, data = line.partition(b"\t")
            if key in wanted:
                witness = tuple(map(int, data.split()))
                require(
                    len(witness) >= 7
                    and len(witness) == 7 + 7 * witness[6]
                    and min(witness) >= 0
                    and witness[3] > 0
                    and witness[5] <= 1,
                    "Malformed training witness",
                )
                sites[int(key)].append(witness)
    for i, rows in sites.items():
        if rows:
            require(
                len({w[0] for w in rows}) == len(rows),
                f"Duplicate training vote at {i}",
            )
            width = max(w[3] for w in rows)
            sites[i] = sorted(
                (w for w in rows if w[3] == width), key=lambda w: (-w[4], w[0])
            )
    return sites


def verify_votes(base: Path, split: str, sample: Sample) -> dict[int, str]:
    """Derive original, moved and corresponding unchanged winners from the saved sites."""
    sites = _widest(base, split, sample)
    needed = {w[0] for rows in sites.values() for w in rows}
    with (base / "train.clean.txt").open("rb") as train:
        labels = {
            i: line.removesuffix(b"\n").decode().casefold()
            for i, line in enumerate(train)
            if i in needed
        }
    require(labels.keys() == needed and all(labels.values()), "Missing training label")
    tags: dict[int, str] = {}
    for i, rows in sites.items():
        outputs = sample[i].answers
        if not rows:
            require(
                outputs["repeated"] == outputs["shared"] == outputs["donor"],
                f"Unsupported change at {i}",
            )
            tags[i] = "no_site"
            continue
        prompt = sample[i].source.prompt.casefold().split()
        old = [labels[w[0]] for w in rows]
        new = [_replacement(w, name, prompt) for w, name in zip(rows, old, strict=True)]
        k = _winner(new)
        require(
            outputs["shared"] == ("end", old[_winner(old)])
            and outputs["repeated"] == ("end", new[k])
            and outputs["donor"] == ("end", old[k]),
            f"Winning descriptions differ at {i}",
        )
        chosen = rows[k]
        tags[i] = (
            ",".join(
                (
                    "one" if chosen[6] == 1 else "several",
                    "equal" if chosen[10::7] == chosen[11::7] else "unequal",
                    "reverse" if chosen[5] else "one_way",
                    "single_vote" if new.count(new[k]) == 1 else "supported",
                )
            )
            if chosen[6]
            else "no_transfer"
        )
    return tags
