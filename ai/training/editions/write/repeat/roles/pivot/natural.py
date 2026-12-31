"""Ask which group of forms fits a lone occurrence in an ordinary passage."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.pivot.inputs import DATA
from ai.training.editions.write.repeat.roles.pivot.origins import SEARCH, winner
from ai.training.editions.write.repeat.roles.pivot.run import Rules
from ai.training.editions.write.repeat.roles.run import compile_tools

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.run import Seq

PARTS = ("dev", "test")
METHODS = ("constant", "adjacent", *SEARCH)


def eligible(split: str) -> Iterator[tuple[int, Seq, Seq]]:
    """Select a single source occurrence, leaving the target for separate scoring."""
    for i, (x, y) in enumerate(TRANSFER.examples(split)):
        if x.count("you") == 1:
            yield i, x, y


def write() -> None:
    """Use source positions only, omitting the earlier rendered word here."""
    _, extra = compile_tools(DATA)
    rules = Rules.read(TRANSFER, {"you"}, extra)
    group = rules.origins.intervals["you"]
    sites = rules.origins.table.sites
    n: Counter[int] = Counter()
    with (DATA / "forms").open("w", encoding="utf-8") as f:
        for w, g in sorted(group.forms.items()):
            obs = sites[("you", w)].n
            n[g] += obs
            print(w, g, obs, file=f)
    default = winner(n)
    if default < 0:
        raise ValueError("No prevailing group")
    for split in PARTS:
        with (DATA / (split + ".roles")).open("w", encoding="utf-8") as f:
            for i, x, _ in eligible(split):
                j = x.index("you")
                adjacent = group.group(x[j - 1]) if j else -1
                votes, cut = group.infer(x, -1, j, -1)
                print(
                    i,
                    j,
                    cut.e if cut else "-",
                    default,
                    adjacent,
                    *(votes[k] for k in SEARCH),
                    file=f,
                )


@dataclass
class Tally:
    """Track abstentions and the effect of reverting to the common form."""

    n: int = 0
    decided: int = 0
    right: int = 0
    filled: int = 0
    plus: int = 0
    minus: int = 0

    def add(self, z: int, key: int, default: int) -> None:
        """Resolve every abstention using the training majority."""
        self.n += 1
        self.decided += z >= 0
        self.right += z == key
        self.filled += (default if z < 0 else z) == key
        self.plus += z == key and key != default
        self.minus += z >= 0 and z != key and key == default


def score() -> None:
    """Keep passages with only one of the four forms in the other edition."""
    groups = {}
    for line in (DATA / "forms").read_text(encoding="utf-8").splitlines():
        w, g, _ = line.split()
        groups[w] = int(g)
    tally: dict[tuple[str, str, str], Tally] = defaultdict(Tally)
    for split in PARTS:
        records = (DATA / (split + ".roles")).read_text(encoding="utf-8").splitlines()
        for (i, x, y), row in zip(eligible(split), records, strict=True):
            r, pos, word, *values = row.split()
            j = x.index("you")
            if int(r) != i or int(pos) != j:
                raise ValueError("Different source position")
            forms = [w for w in y if w in groups]
            if len(forms) != 1:
                continue
            truth = groups[forms[0]]
            panels = ["all", forms[0]]
            if word != "-":
                panels.extend(("chosen", "the" if word == "the" else "other"))
            if j and x[j - 1] in {"before", "after"}:
                panels.append("before_or_after")
            for k, v in zip(METHODS, values, strict=True):
                for name in panels:
                    tally[(split, name, k)].add(int(v), truth, int(values[0]))
    with (DATA / "natural.tsv").open("w", encoding="utf-8") as f:
        print("split", "panel", "method", *vars(Tally()), sep="\t", file=f)
        for label, c in tally.items():
            print(*label, *vars(c).values(), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["write", "score"])
    {"write": write, "score": score}[parser.parse_args().action]()
