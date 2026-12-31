"""Give the writer independent openings. Keep hidden text and reuse tests separate."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import EDITIONS
from ai.training.corpus.editions.overlap import MINIMUM, letters
from ai.training.editions.unpaired.cohort import (
    FRESH,
    OUT,
    PILOT,
    directions,
    joined,
    passages,
    selection,
)
from ai.training.editions.write.run import WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.corpus.editions.lookup import Row
    from ai.training.editions.unpaired.cohort import Words


def windows(words: Words, width: int) -> Iterator[Words]:
    """Keep every interval inside its own complete reading."""
    for i in range(len(words) - width + 1):
        yield words[i : i + width]


def inventory(split: str, *, pilot: bool) -> Iterator[tuple[int, Words]]:
    """Include even old training/development rows dropped from the new editions."""
    for edition in EDITIONS if pilot else (*EDITIONS, *FRESH):
        restrict = not pilot and split == "test"
        yield from enumerate(passages(edition, split, restricted=restrict))


class Exposure(NamedTuple):
    """Two independent checks on the actual requested wording."""

    blocked: set[int]
    new: set[Words]

    @classmethod
    def build(cls, split: str) -> Exposure:
        """Index held-out windows and remove them on finding an earlier witness."""
        pilot = split == "dev"
        if split not in {"dev", "test"}:
            raise ValueError("Choose development or test")
        absent: dict[int, set[Words]] = defaultdict(set)
        new: set[Words] = set()
        for _, x in inventory(split, pilot=pilot):
            new.update(windows(x, WIDE))
            visible = letters(x)
            width = min(MINIMUM, len(visible))
            if width:
                absent[width].update(windows(visible, width))
        for earlier in ("train",) if pilot else ("train", "dev"):
            for _, x in inventory(earlier, pilot=pilot):
                if earlier == "train":
                    new.difference_update(windows(x, WIDE))
                visible = letters(x)
                for width, bucket in absent.items():
                    if bucket:
                        bucket.difference_update(windows(visible, width))
        blocked: set[int] = set()
        for i, x in inventory(split, pilot=pilot):
            visible = letters(x)
            width = min(MINIMUM, len(visible))
            if width and any(s not in absent[width] for s in windows(visible, width)):
                blocked.add(i)
        return cls(blocked, new)

    def novel(self, x: Words, prefix: Words, answer: Words) -> bool:
        """Require a real six absent in training and both parts of the request."""
        return (
            answer in self.new
            and answer not in windows(x, WIDE)
            and answer not in windows(prefix, WIDE)
        )


def requests(examples: list[Row], a: str, b: str) -> Iterator[tuple[int, int]]:
    """Order each prefix length by visible wording only. Ties give identical bytes."""
    for k in range(max(len(r.text[b]) for r in examples) + 1):
        available = (
            (r.text[a], r.text[b][:k], r.row) for r in examples if len(r.text[b]) >= k
        )
        for _, _, i in sorted(available):
            yield i, k


def prepare(pair: str, split: str, exposure: Exposure, out: Path = OUT) -> None:
    """Write the anonymous requests and matching private answer keys."""
    target = out / pair
    target.mkdir(parents=True, exist_ok=True)
    a, b = pair.split("-")
    examples = list(joined(pair, split))
    with (target / "evaluation.tsv").open("w", encoding="utf-8") as answers:
        for row in examples:
            x, y = row.text[a], row.text[b]
            print(row.row, *row.ref, " ".join(x), " ".join(y), sep="\t", file=answers)
    count = 0
    with (
        (target / "requests.tsv").open("w", encoding="utf-8") as prompts,
        (target / "positions.tsv").open("w", encoding="utf-8") as positions,
    ):
        for i, k in requests(examples, a, b):
            row = examples[i]
            x, y = row.text[a], row.text[b]
            prefix = y[:k]
            print(" ".join(x), " ".join(prefix), sep="\t", file=prompts)
            clear = i not in exposure.blocked
            novel = exposure.novel(x, prefix, y[k : k + WIDE])
            print(i, k, int(clear), int(novel), sep="\t", file=positions)
            count += 1
    print(pair, split, len(examples), count, flush=True)


if __name__ == "__main__":
    selected = selection(__doc__)
    part = "dev" if selected == PILOT else "test"
    flags = Exposure.build(part)
    print(part, "overlap", len(flags.blocked), flush=True)
    for direction in directions(selected):
        prepare(direction, part, flags)
