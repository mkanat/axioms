"""Check exactly which paired strings reached the writer in either direction."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.checks.overlap import FRESH, ROOT
from ai.training.editions.unpaired.checks.rekey import STAGES, original

if TYPE_CHECKING:
    from pathlib import Path

type Pairs = Counter[tuple[str, str]]


def read(path: Path, *, reverse: bool = False) -> Pairs:
    """Count texts including repeated strings. Never assign an address to a tie."""
    result: Pairs = Counter()
    with path.open(encoding="utf-8") as f:
        for line in f:
            x, y = line.removesuffix("\n").split("\t")
            result[(y, x) if reverse else (x, y)] += 1
    return result


def margin(pairs: Pairs, side: int) -> Counter[str]:
    """Discard the pairing while retaining each occurrence."""
    return Counter(z[side] for z in pairs.elements())


def projection(line: str) -> str:
    """Keep the same alphabetic tokens used for passage competition."""
    return " ".join(filter(str.isalpha, line.split()))


def frequencies(pairs: Pairs) -> tuple[Counter[str], Counter[str]]:
    """Find ambiguities including texts which differ only in discarded tokens."""
    return (
        Counter(projection(x) for x, _ in pairs.elements()),
        Counter(projection(y) for _, y in pairs.elements()),
    )


def controls(samples: dict[str, Pairs], truth: Pairs) -> None:
    """Check every changed association by the exact supplied strings."""
    if truth != samples["oracle"] or (truth & samples["second"]) != samples["verified"]:
        raise ValueError("Incorrect reference or verified subset")
    for a, b in (("second", "shuffle"), ("second", "nearby"), ("oracle", "random")):
        if any(margin(samples[a], i) != margin(samples[b], i) for i in (0, 1)):
            raise ValueError(f"Different training inventories {a} and {b}")
        if a == "second" and samples[a] & samples[b]:
            raise ValueError(f"Retained association in {b}")
    for i, name in enumerate(("source", "target")):
        if not samples[name] <= truth or margin(samples[name], i) != margin(
            samples["second"], i
        ):
            raise ValueError(f"Incorrect reference subset {name}")
    quota = samples["quota"]
    if not quota <= truth or quota.total() != samples["second"].total():
        raise ValueError("Incorrect sample size or assignment in quota")
    size = min(samples["first"].total(), samples["second"].total())
    for name in ("first", "second"):
        subset = samples["equal" + name]
        if not subset <= samples[name] or subset.total() != size:
            raise ValueError(f"Invalid matched count subset for {name}")


def audit(pair: str) -> None:
    """Compare recovered and true pair multiplicities without matching tied IDs."""
    a, b = pair.split("-")
    restricted = a in FRESH or b in FRESH
    x, y = (
        [" ".join(row) for row in original(e, restricted=restricted)] for e in (a, b)
    )
    truth = Counter(zip(x, y, strict=True))
    left, right = frequencies(truth)
    ambiguous = sum(
        left[projection(u)] > 1 or right[projection(v)] > 1 for u, v in truth.elements()
    )
    base = ROOT / "cohort" / pair
    reverse = ROOT / "cohort" / f"{b}-{a}"
    samples: dict[str, Pairs] = {}
    for name in (
        *STAGES,
        "shuffle",
        "nearby",
        "random",
        "oracle",
        "source",
        "target",
        "quota",
        "verified",
        "equalfirst",
        "equalsecond",
    ):
        observed = samples[name] = read(base / "pairs" / f"{name}.tsv")
        opposite = {"source": "target", "target": "source"}.get(name, name)
        if observed != read(reverse / "pairs" / f"{opposite}.tsv", reverse=True):
            raise ValueError(f"Different training pairs in reverse {pair} {name}")
        if name in STAGES:
            if observed != read(base / "align" / f"{name}.tsv"):
                raise ValueError(
                    f"Writer did not receive the recovered pairs in {name}"
                )
            if any(
                left[projection(u)] != 1 or right[projection(v)] != 1
                for u, v in observed
            ):
                raise ValueError(f"Projected tie selected at {name}")
    controls(samples, truth)
    for name in (*STAGES, "shuffle", "nearby", "random"):
        observed = samples[name]
        print(
            pair,
            name,
            len(x),
            ambiguous,
            observed.total(),
            (truth & observed).total(),
            sep="\t",
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", nargs="+")
    print("pair\tcondition\taddresses\tambiguous\tproposed\tpossible", flush=True)
    for item in parser.parse_args().pairs:
        audit(item)
