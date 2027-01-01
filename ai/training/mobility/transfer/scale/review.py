"""Sample paired cases and a prespecified high-coverage test for blind review."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random

from ai.training.corpus.prepare import number
from ai.training.mobility.transfer.scale.generate import (
    LIMITS,
    OUT,
    Choice,
    held,
    vocabulary,
)


@dataclass(frozen=True)
class Edit(Choice):
    """An offered substitution in a particular held sentence."""

    row: int
    i: int
    doc: str
    a: str
    rule: str
    sight: str

    @property
    def key(self) -> tuple[int, int]:
        """The held position."""
        return self.row, self.i

    def high(self, percent: int) -> bool:
        """Apply coverage threshold after the minimum evidence threshold."""
        return self.shared >= 100 and 100 * self.shared >= percent * self.size_a


type Series = dict[tuple[int, str], dict[tuple[int, int], Edit]]
type Sample = list[tuple[str, int, Edit]]


def read() -> Series:
    """Recover population from temporary training output."""
    result: Series = defaultdict(dict)
    for limit in LIMITS:
        with (OUT / f"{limit}.jsonl").open(encoding="utf-8") as source:
            for line in source:
                e = Edit(**json.loads(line))
                result[(limit, e.rule)][e.key] = e
    return result


def sample(series: Series) -> Sample:
    """Use independent seeds to select both samples with replacement."""
    final = list(series[(100, "free")].values())
    for cutoff in (90, 80, 70, 0):
        pool = [e for e in final if e.high(cutoff) and e.sight == "new"]
        print("eligible", cutoff, len(pool), len({e.a for e in pool}))
        if pool:
            break
    if not pool:
        raise ValueError("No eligible cases")
    primary = pool if len(pool) <= 96 else Random(93114).choices(pool, k=96)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    paired = Random(37209).choices(final, k=96)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    result: Sample = [("primary", 100, e) for e in primary]
    for (limit, _), edits in sorted(series.items()):
        result.extend(("paired", limit, edits[e.key]) for e in paired)
    # Exploratory census, added after seeing the support at the stricter cutoff.
    result.extend(("census", 100, e) for e in final if e.high(95) and e.sight == "new")
    return result


def blind(sampled: Sample) -> dict[Edit, int]:
    """Assign shuffled IDs and distribute variants across readers."""
    slots = {(s.row, s.i): s for s in held(vocabulary())}
    sentences = {e: slots[e.key].replace(e.b) for _, _, e in sampled}
    original = {sentences[e] for name, _, e in sampled if name != "census"}
    extra = set(sentences.values()) - original
    texts = [
        t
        for group in (original, extra)
        for t in sorted(group, key=lambda t: number("shuffle:" + t))
    ]
    ids = {t: i for i, t in enumerate(texts)}
    groups: dict[int, list[str]] = defaultdict(list)
    used: Counter[int] = Counter()
    for row, t in sorted(
        {(e.row, t) for e, t in sentences.items()},
        key=lambda pair: number("variants:" + pair[1]),
    ):
        if t in extra:
            groups[6].append(f"{ids[t]:03}\t{t}")
            continue
        batch = (number(str(row)) + used[row]) % 6
        used[row] += 1
        groups[batch].append(f"{ids[t]:03}\t{t}")
    for batch, lines in sorted(groups.items()):
        print(batch, len(lines))
        (OUT / f"blind{batch}.txt").write_text(
            "\n".join(sorted(lines)) + "\n", encoding="utf-8"
        )
    return {e: ids[t] for e, t in sentences.items()}


if __name__ == "__main__":
    blind(sample(read()))
