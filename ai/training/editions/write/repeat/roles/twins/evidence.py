"""Show actual signed-position evidence, repeated contexts and a coupling control."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import rows
from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.matrix import observations
from ai.training.editions.write.repeat.roles.run import command, compile_tools
from ai.training.editions.write.repeat.roles.twins.columns import METHODS, visible
from ai.training.editions.write.repeat.roles.twins.run import ARMS
from ai.training.editions.write.repeat.roles.twins.score import Together, trials
from ai.training.editions.write.repeat.roles.twins.verify import DATA
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.roles.twins.columns import Offsets
    from ai.training.editions.write.repeat.roles.twins.score import Pair


class Site(NamedTuple):
    """One training position represented without the searched bitsets."""

    ref: str
    form: str
    cells: Offsets


def relevant(w: str, forms: set[str]) -> Iterator[Site]:
    """Keep the addresses for independently inspecting a decision."""
    _, exe = compile_tools(DATA)
    source = TRANSFER.folder / "train"
    lines = command([exe, source, "align"]).splitlines()
    passages = rows("train", (TRANSFER.a, TRANSFER.b))
    for r, (x, y), line in zip(
        passages, TRANSFER.examples("train"), lines, strict=True
    ):
        a, b = (*x, END), (*y, END)
        for (i, j), (u, v) in pairwise(observations(line)):
            if a[i] != w or b[j] not in forms or u - i > WIDE or v - j > WIDE:
                continue
            address = f"{r.ref.book} {r.ref.chapter}:{r.ref.verse}"
            yield Site(address, b[j], visible(a, b, i, j))


def describe(p: Pair, sites: list[Site], same: set[str], trace: list[str]) -> None:
    """Recalculate every count at the selected depth by enumerating actual sites."""
    t = p.a.t
    r = p.a.r
    line = trace[t.row * 4 + 1].split("\t")[METHODS.index("joined")]
    choice, d, n, m = line.split()
    q = visible((*t.q.x, END), t.q.prefix, t.q.j, len(t.q.prefix))
    groups: dict[bool, list[tuple[str, str, list[str]]]] = defaultdict(list)
    for s in sites:
        cells = [
            f"{k:+d} {v}" for k, v in q.items() if abs(k) > 1 and s.cells.get(k) == v
        ]
        if len(cells) >= int(d):
            groups[s.form in same].append((s.ref, s.form, cells))
    if len(groups[True]) != int(n) or len(groups[False]) != int(m):
        raise ValueError("Direct vote counts disagree")
    method = ARMS.index("joined")
    if choice != r.answer[method][r.current]:
        raise ValueError("Issued wording differs")
    print(p.key, p.role, "source", *t.q.x)
    print("given", *t.q.prefix)
    print("singular", *p.a.continuation(method))
    print("plural", *p.b.continuation(method))
    print("choice", choice, "positions", d, "earlier", n, "other", m)
    for name in (True, False):
        for address, form, cells in groups[name]:
            print(address, form, *cells)
    print()


def summarize(units: list[Pair]) -> None:
    """Take one vote per distinct three-position source wording."""
    for name in (
        "outside",
        "joined",
        "joined_left",
        "joined_reverse",
        "joined_reflect",
    ):
        k = ARMS.index(name)
        signs: Counter[tuple[str, str]] = Counter()
        for i in range(1, len(units), 4):
            s, o = units[i], units[i + 2]
            result = Together()
            result.add(s, o, k)
            signs[s.near()] += result.word - result.reverse
        print(
            name,
            "distinct",
            len(signs),
            "up",
            sum(v > 0 for v in signs.values()),
            "down",
            sum(v < 0 for v in signs.values()),
        )


def run() -> None:
    """Inspect the selected positive and negative examples and all source types."""
    x, u, v, a, b, n, m = (
        (DATA / "aligned.tsv").read_text(encoding="utf-8").splitlines()[0].split()
    )
    first = {u, a if int(n) > int(m) else b}
    all_forms = {u, v, a, b}
    sites = list(relevant(x, all_forms))
    items = list(trials("matched"))
    trace = (DATA / "matched" / "trace").read_text(encoding="utf-8").splitlines()
    for p in items:
        if p.key in {"march01", "prism12"} and p.start == "near":
            same = first if p.a.key().prior in first else all_forms - first
            describe(p, sites, same, trace)
    summarize(items)


if __name__ == "__main__":
    run()
