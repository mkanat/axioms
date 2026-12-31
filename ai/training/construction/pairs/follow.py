"""Select an additional disjoint test of order and construction."""

from __future__ import annotations

from ai.training.construction.pairs.blind import controls, rows
from ai.training.construction.pairs.panel import WORK, Inventory, corpus_rows
from ai.training.construction.run import HERE
from ai.training.corpus.prepare import number


def select() -> None:
    """Reserve held-out rows and words disjoint from every earlier survey."""
    used = set((WORK / "requests.txt").read_text().split())
    for name in ("requests.txt", "requests2.txt"):
        used.update((HERE / name).read_text().split())
    reserved = {(corpus, int(i)) for _, _, corpus, i, *_ in rows(WORK / "panel.tsv")}
    control = {frozenset(text[:-1].split()) for text in controls()}
    examples = {(corpus, i): line for corpus, i, _, line in corpus_rows("test")}
    inventory = Inventory()
    candidates = [ex for ex, known in inventory.references() if not known]
    selected = []
    for ex in sorted(candidates, key=lambda ex: number(str(ex))):
        if used.intersection(ex[2:]) or ex[:2] in reserved:
            continue
        if frozenset(examples[ex[:2]].casefold().split()[:-1]) in control:
            continue
        used.update(ex[2:])
        reserved.add(ex[:2])
        selected.append(ex)
    with (WORK / "follow_pool.tsv").open("w") as stream:
        for ex in selected:
            print(*ex, sep="\t", file=stream)
    print("Disjoint pairs", len(selected))
    with (WORK / "follow_all.txt").open("w") as stream:
        for request in sorted(ex.request for ex in selected):
            print(request, file=stream)
    for prefix, panel in (
        ("follow", selected[:80]),
        ("unit", selected[80:160]),
        ("length", selected[160:]),
    ):
        with (WORK / f"{prefix}_panel.tsv").open("w") as stream:
            for i, ex in enumerate(panel, 1):
                print(
                    i,
                    "new",
                    *ex,
                    inventory.count[ex.first],
                    inventory.count[ex.second],
                    0,
                    sep="\t",
                    file=stream,
                )
        with (WORK / f"{prefix}_witnesses.tsv").open("w") as stream:
            for i, ex in enumerate(sorted(panel, key=lambda ex: number(ex.request)), 1):
                print(i, ex.request, examples[ex[:2]], sep="\t", file=stream)
        with (WORK / f"{prefix}_requests.txt").open("w") as stream:
            for request in sorted(ex.request for ex in panel):
                print(request, file=stream)


if __name__ == "__main__":
    select()
