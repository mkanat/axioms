"""Keep order, relation, sentence quality and abstention separate."""

from __future__ import annotations

import argparse
from hashlib import sha256
from statistics import mean
from typing import NamedTuple

from ai.training.construction.pairs.blind import HERE, controls, direct, rows
from ai.training.construction.pairs.panel import WORK

DIGESTS = {
    "panel": "ae424bd5248834282b4dc2637c092503ef2db2b73e0186a190629db1105fab68",
    "witnesses": "ccc9429db7d34a5be92f0ac0e03050e6321d7ab338ec6b0ac4d47d202e75b043",
    "outputs": "88a0db22ea767184ce0cf5b996f2ea65f4edf1f22fecf652f0d79a9d0e536c2f",
    "orders": "8740ef715a4d9c21a5a6ce99ce52007733e33322eb4034cae2c0d264576300db",
    "fluency": "73da6624c55e0e9a1cd166ae5ceb9b58bc455055984eec41539c9e21af284601",
    "relation": "2654ca836a87ca6df7a274409de194f705eade3091a8fabb34200753038710e3",
}


FOLLOW = {
    "pool": "79535b833534bc9b1fda8701ef10bb12db5eda63aeaae8ad1d29e121f51ec035",
    "panel": "42f09336a84ddfc1b36876f1f57ca42aab62999e6eafe5b0032655d9ea893898",
    "witnesses": "64de0041bfd091ed5d77d5a9b1b3812139e2310557c121ac080d9b5a48d21f1f",
    "outputs": "d7b1d993a71e57c6aaa980fe48a640df013e49a21fbf735ccb7ef885b6936965",
    "orders": "6d473223f881d70fbfa963d91cf2422208eea851d47e069539fa39f2d846144d",
    "fluency": "8db00883cadaebae5d7998927702a6bd47a42ea400b8624955891a8162022eac",
    "relation": "d7b4056cb1f793badebb516c35e305ff9916c750d3239467d86401022b4cb9c5",
}


UNIT = {
    "panel": "7d77136d2b115361e6afa0fb051f671b93c4cd5f24be3258f1467a8793f489a3",
    "witnesses": "267cbf43aba997076a0a4fc8c4df1f9f65865cbdf85efd55d185b70df28c9598",
    "outputs": "c55556c28166f097a08dee3b47f5c95b87ca23362956311684eae85ebaa2a1d4",
    "fluency": "101f73af6a2c707cf1c77204f80ab7162977f162044f4eabc6f6135934834460",
    "relation": "25205d9d6952f392a0574449c0833827c43f568cfa03b4ab113c856f69880dc8",
}


LENGTH = {
    "panel": "c2261f547d3919326dca0b2b8a35e1bd85ae6023d6c05740d56642387d63ce72",
    "witnesses": "52f37ae74cc147de7cf6598584e7e9b2e774a0fc70de3d80bdefe50a04660e89",
    "outputs": "f69e6de50c081c936910aedcea1727e5d051fc319d567f041057219651e058e9",
    "fluency": "97bd417e328a36f8206b654d0ce3b5acd21c147901d17910f616ebc2c57d9c86",
    "relation": "f6637dc2b89fe55794f9af87aedfb34e9fbf945f0487ced05a93c540cc5a9ed5",
}


class Result(NamedTuple):
    """A single output and the intersection of each pair of judgments."""

    text: str
    complete: bool
    coherent: bool
    relation: bool
    order: bool
    run: float
    tied: bool


def ratings(pack: str, file: str) -> dict[tuple[str, ...], tuple[str, str]]:
    """Verify blind IDs before assigning grades."""
    data = rows(WORK / f"{pack}.tsv")
    grades = rows(HERE / f"{file}.tsv")
    output = {}
    for (i, *words), (j, a, b) in zip(data, grades, strict=True):
        if i != j:
            raise ValueError("Rating ID mismatch")
        output[tuple(words)] = (a, b)
    print(pack, "judge agreement", sum(a == b for _, a, b in grades), "/", len(grades))
    return output


def orientation(selected: set[str], order: dict[str, str], prefix: str = "") -> None:
    """Split tied decisions and compare fractions exactly."""
    wins = [0.0] * 3
    ties = [0] * 3
    path = WORK / f"{prefix}orders.tsv"
    expected = FOLLOW["orders"] if prefix else DIGESTS["orders"]
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected orientation data")
    for q, *data in rows(path):
        if q not in selected:
            continue
        a, b, c, d = map(int, data)
        if order[q] != q.split()[0]:
            a, b, c, d = c, d, a, b
        for i, (u, v) in enumerate(((a, c), (b, d), (b * c, a * d))):
            wins[i] += (u > v) + 0.5 * (u == v)
            ties[i] += u == v
    print("possible, linked, proportion", wins, "of", len(selected), "ties", ties)


def read_results(
    prefix: str, digests: dict[str, str]
) -> tuple[
    dict[str, str], dict[str, str], dict[str, str], dict[str, dict[str, Result]]
]:
    """Read locked outputs and intersect blind judgments."""
    for name, expected in digests.items():
        if sha256((WORK / f"{prefix}{name}.tsv").read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unrecognized pack {name}")
    ratings(prefix + "witnesses", prefix + "references")
    clear = direct(prefix)
    fluency = {
        s: min(int(a), int(b))
        for (s,), (a, b) in ratings(prefix + "fluency", prefix + "fluency").items()
    }
    relations = {
        (q, s): a == b == "Y"
        for (q, _, s), (a, b) in ratings(
            prefix + "relation", prefix + "relation"
        ).items()
    }
    for source in ("original", "permuted"):
        labels = [fluency[text] for text, name in controls().items() if name == source]
        print(
            source,
            "complete",
            sum(g >= 1 for g in labels),
            "coherent",
            labels.count(2),
            "/",
            len(labels),
        )
    kinds = {}
    first = {}
    blocks = {}
    for i, kind, _, _, a, b, *_ in rows(WORK / f"{prefix}panel.tsv"):
        request = " ".join(sorted([a, b]))
        kinds[request], first[request], blocks[request] = kind, a, i
    results: dict[str, dict[str, Result]] = {}
    for q, rule, s, n, k, tied, *_ in rows(WORK / f"{prefix}outputs.tsv"):
        words = s[:-1].split()
        ordered = next(w for w in words if w in q.split()) == first[q]
        results.setdefault(rule, {})[q] = Result(
            s,
            fluency[s] >= 1,
            fluency[s] == 2,
            relations[(q, s)] if q in clear else False,
            ordered,
            int(k) / int(n),
            bool(int(tied)),
        )
    return kinds, first, blocks, results


def _table(
    results: dict[str, dict[str, Result]], subset: set[str], methods: tuple[str, ...]
) -> None:
    print("rule n ordered complete coherent relation both mean-run tied words")
    for name in methods:
        data = results[name]
        part = [data[q] for q in subset if q in data]
        print(
            name,
            len(part),
            sum(v.order for v in part),
            sum(v.complete for v in part),
            sum(v.coherent for v in part),
            sum(v.relation for v in part),
            sum(v.coherent and v.relation for v in part),
            f"{mean(v.run for v in part):.3f}",
            sum(v.tied for v in part),
            f"{mean(len(v.text.split()) for v in part):.2f}",
        )


def summarize() -> None:
    """Score the same requested Masses for each rule."""
    kinds, first, blocks, results = read_results("", DIGESTS)
    clear = direct()
    common = set.intersection(*(set(data) for data in results.values()))
    for kind in ("new", "known"):
        chosen = {q for q in kinds if kinds[q] == kind}
        print(kind, len(chosen), "direct", len(chosen & clear.keys()))
        orientation(chosen, first)
        for subset in (chosen, chosen & common):
            print("requests", len(subset), "direct", len(subset & clear.keys()))
            _table(results, subset, ("mass", "inside", "loose", "linked", "middle"))
    print("coherence wins on matched requests, counting abstentions as failures")
    for name, data in results.items():
        new, known = (
            {blocks[q] for q, v in data.items() if kinds[q] == group and v.coherent}
            for group in ("new", "known")
        )
        print(name, "new only", len(new - known), "known only", len(known - new))
    print("Both relation and coherence")
    for name, data in results.items():
        for q, v in data.items():
            if v.relation and v.coherent:
                print(name, kinds[q], q, v.text, sep="\t")


def followup() -> None:
    """Test the prior direction result on disjoint pairs, then compare the four rankings."""
    _, first, _, results = read_results("follow_", FOLLOW)
    pool = rows(WORK / "follow_pool.tsv")
    for name in ("brown", "books", "both"):
        direction = {
            " ".join(sorted([x, y])): x
            for corpus, _, x, y in pool
            if name in {corpus, "both"}
        }
        print(name)
        orientation(set(direction), direction, "follow_")
    print("Construction", len(first), "direct", len(direct("follow_")))
    orientation(set(first), first, "follow_")
    _table(results, set(first), ("loose", "direction", "matrix", "alignment"))
    _gains(results, "loose")


def unit() -> None:
    """Compare alternative frame choices with an arbitrary eligible frame."""
    _, first, _, results = read_results("unit_", UNIT)
    print("Construction", len(first), "direct", len(direct("unit_")))
    orientation(set(first), first, "follow_")
    _table(results, set(first), ("loose", "hash", "unit", "columns", "runs"))
    _gains(results, "hash")


def length() -> None:
    """Match order and length, then also pair position and terminal mark."""
    _, first, _, results = read_results("length_", LENGTH)
    print("Construction", len(first), "direct", len(direct("length_")))
    orientation(set(first), first, "follow_")
    _table(
        results,
        set(first),
        (
            "hash",
            "columns",
            "length_columns",
            "place_columns",
            "runs",
            "length_runs",
            "place_runs",
        ),
    )
    for rule in ("columns", "runs"):
        print("Gains over controls for", rule)
        for variant in ("hash", f"length_{rule}", f"place_{rule}"):
            _gains(
                {rule: results[rule], variant: results[variant]}, variant, detail=False
            )
        for q, v in results[rule].items():
            if v.relation and v.coherent:
                print(rule, q, v.text, sep="\t")


def _gains(
    results: dict[str, dict[str, Result]], comparison: str, *, detail: bool = True
) -> None:
    baseline = results[comparison]
    print("against", comparison)
    for name, data in results.items():
        if name == comparison:
            continue
        print(
            name,
            "different outputs",
            sum(
                q not in baseline or v.text != baseline[q].text for q, v in data.items()
            ),
        )
        for both in (False, True):
            current, prior = (
                {q for q, v in part.items() if v.coherent and (v.relation or not both)}
                for part in (data, baseline)
            )
            print(
                "both" if both else "coherence",
                "gains",
                len(current - prior),
                "losses",
                len(prior - current),
            )
        if not detail:
            continue
        for q, v in data.items():
            if v.relation and v.coherent:
                print(name, q, v.text, sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--follow", action="store_true")
    mode.add_argument("--unit", action="store_true")
    mode.add_argument("--length", action="store_true")
    args = parser.parse_args()
    if args.follow:
        followup()
    elif args.length:
        length()
    elif args.unit:
        unit()
    else:
        summarize()
