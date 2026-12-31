"""Print auditable demonstrations, including direct English IDs and attribution."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.demonstrated.alignment import derive, distinct, extract, load, ordered
from ai.training.demonstrated.withheld import withhold

if TYPE_CHECKING:
    from ai.training.demonstrated.alignment import Corpus, IDs, Pair, Seeds, Table


def names(pair: Pair) -> str:
    """Show a small Collection exactly as analyzed."""
    a, b = pair
    return f"[{' '.join(a)}] ↔ [{' '.join(b)}]"


class Trace(NamedTuple):
    """Keep source rows available for auditing every derivation."""

    corpus: Corpus
    demonstrations: Seeds
    table: Table

    def display(self, pair: IDs, indent: str) -> None:
        """Credit each Tatoeba sentence by its recorded contributor and ID."""
        for i in pair:
            text, owner, group = self.corpus.rows[i]
            print(
                indent,
                owner,
                f"https://tatoeba.org/en/sentences/show/{i}",
                group,
                " ".join(text),
            )

    def explain(self, key: Pair, indent: str = "") -> None:
        """Reconstruct a first successful cut or an original association."""
        info = self.table[key]
        print(
            indent,
            names(key),
            info.reason,
            "pass",
            info.depth,
            "supports",
            info.supports,
        )
        deeper = indent + "  "
        if info.depth == 0:
            self.display(self.demonstrations[key][0], deeper)
            return
        step = info.step
        if step is None or info.wider is None:
            raise ValueError("No parent assigned to this proof")
        if info.reason == "linked":
            self.explain(step.anchor, deeper)
        elif info.reason == "mass":
            x, y = info.wider
            i, j = step.left, step.right
            same = x[i] if step.start else x[-1 - i]
            other = y[j] if step.start else y[-1 - j]
            if same != other:
                raise ValueError("The exposed Masses differ")
            print(deeper, "shared", same)
        else:
            raise ValueError("Incomplete proof")
        print(deeper, "from Start" if step.start else "from End", names(step.anchor))
        self.explain(info.wider, deeper)


def main() -> None:
    """Inspect one derivation or all corroborated exchanges unique to joint reuse."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", nargs=2)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument(
        "--method", choices=["linked", "combined", "mass"], default="combined"
    )
    parser.add_argument(
        "--training", choices=["full", "hidden", "isolated"], default="isolated"
    )
    args = parser.parse_args()
    train = load("train")
    seeds = extract(train.rows, train.direct)
    source = (
        seeds
        if args.training == "full"
        else withhold(seeds, disjoint=args.training == "isolated")
    )
    table = derive(source, args.depth, args.method)
    trace = Trace(train, source, table)
    print("Tatoeba, CC BY 2.0 FR. Text tokenized and case folded.")
    if args.pair:
        a, b = args.pair
        selected = [ordered(tuple(a.casefold().split()), tuple(b.casefold().split()))]
    else:
        separate = derive(source, args.depth, "mass") | derive(
            source, args.depth, "linked"
        )
        selected = sorted(
            k for k in table.keys() - separate.keys() if distinct(*k) and k in seeds
        )
    for exchange in selected:
        if exchange not in table:
            print("No derivation", names(exchange))
            continue
        trace.explain(exchange)
        if exchange in seeds and exchange not in source:
            print("Withheld association")
            trace.display(seeds[exchange][0], "  ")


if __name__ == "__main__":
    main()
