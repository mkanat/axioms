"""Generate the extra interior and its partner without consulting the passage."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.lexicon.opposites.continue_pairs import counts, extensions, patterns
from ai.training.lexicon.opposites.retie import literal, marked
from ai.training.lexicon.opposites.screen import OUT
from ai.training.lexicon.opposites.write import passages

if TYPE_CHECKING:
    from ai.training.lexicon.opposites.continue_pairs import Key

type Sheet = dict[Key, dict[str, int]]


def extended(needed: set[int]) -> Sheet:
    """Retrieve the responses to each longer origin independently of the short ones."""
    result = {}
    for row in marked():
        q = row["channel"]
        if q in needed:
            result[(q, row["x"])] = row
    with (OUT / "choices").open() as source:
        names = next(source).split()
        for line in source:
            a, b, *rest = line.split()
            if int(a) in needed:
                result[(int(a), int(b))].update(
                    {
                        k: v
                        for k, v in zip(names[2:], map(int, rest), strict=True)
                        if k in {"suffix", "ordered", "peers"}
                    }
                )
    return result


def replies(
    raw: Key, token: int, row: dict[str, int], *, known: bool
) -> dict[str, Key]:
    """Keep a literal control and a writer which may extend only an unobserved prefix."""
    answers = {"literal": raw}
    for name in (
        "visible",
        "last",
        "pool",
        "joint",
        "direction",
        "inside",
        "use",
        "suffix",
        "ordered",
        "other",
        "peers",
    ):
        # Treat the generated token as visible for the second step.
        answers[name] = (token, row[name])
    answers["hybrid"] = raw if known and raw[0] != token else answers["ordered"]
    return answers


def run() -> None:
    """Keep both tokens in every reply and use zero for End."""
    paths = {p.channel: p for p in passages()}
    modes = counts()
    links = extensions(patterns(), modes)
    long = extended({p.q for p in links.values()})
    after = {}
    with (OUT / "second").open() as f:
        for line in f:
            c, x, z = map(int, line.split())
            after[(c, x)] = z
    n = 0
    with (OUT / "double").open("w") as dest:
        for item in marked():
            q, x = item["channel"], item["x"]
            if q not in links:
                continue
            p = links[q]
            k = literal(q, x, paths[q], modes)
            raw = (item["visible"], after[k])
            row = long[(p.q, x)]
            plans = replies(raw, p.after[-1], row, known=bool(item["earlier"]))
            if n == 0:
                print("q x earlier longer", *plans, file=dest)
            print(
                q,
                x,
                item["earlier"],
                row["earlier"],
                *(f"{a},{b}" for a, b in plans.values()),
                file=dest,
            )
            n += 1
        print("two-token openings", n)


if __name__ == "__main__":
    run()
