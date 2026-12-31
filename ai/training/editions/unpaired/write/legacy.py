"""Compare sorted full-pair pilots to independently issued earlier forecasts."""

from __future__ import annotations

from collections import Counter

from ai.training.editions.unpaired.write.run import COHORT, FIELDS, HEADER, OUT, WRITERS
from ai.training.editions.write.run import OUT as ORIGINAL


def verify(direction: str) -> int:
    """Compare every shared field on every nonempty development opening."""
    if direction not in {"bbe-ylt", "ylt-bbe"}:
        raise ValueError("Only the old pilot readings have a known comparison")
    old = ORIGINAL / direction
    new = OUT / direction
    prompts = COHORT / direction / "requests.tsv"
    answers: Counter[tuple[str, str]] = Counter()
    total = 0
    with (
        prompts.open(encoding="utf-8") as requests,
        (new / "oracle.tsv").open(encoding="utf-8") as oracle,
    ):
        if oracle.readline() != HEADER:
            raise ValueError("Missing oracle header")
        for request, response in zip(requests, oracle, strict=True):
            if not request.endswith("\t\n"):
                answers[(request, response)] += 1
                total += 1
    with (
        (old / "dev.requests").open(encoding="utf-8") as previous,
        (old / "dev.tsv").open(encoding="utf-8") as forecast,
    ):
        names = forecast.readline().split()
        columns = tuple(names.index(n) for n in ("cut", *FIELDS[1:], *WRITERS))
        for prompt, line in zip(previous, forecast, strict=True):
            cells = line.removesuffix("\n").split("\t")
            output = "\t".join(cells[i] for i in columns) + "\n"
            answers[(prompt, output)] -= 1
    if not total or any(answers.values()):
        raise ValueError("Legacy records differ")
    return total


if __name__ == "__main__":
    for pilot in ("bbe-ylt", "ylt-bbe"):
        print(pilot, verify(pilot), "nonempty openings verified")
