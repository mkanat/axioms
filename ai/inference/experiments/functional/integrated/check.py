"""Check all recorded sizes and summarize the paired comparisons."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent


def _read(name: str, key: str = "input") -> dict[str, dict[str, str]]:
    with (HERE / name).open() as stream:
        rows = list(csv.DictReader(stream))
    out = {row[key]: row for row in rows}
    _require(len(out) == len(rows))
    return out


def _check_archive(row: dict[str, str]) -> int:
    methods = ("packed", "tree", "adaptive", "graph", "ordinal")
    sizes = {m: int(row[m]) for m in methods if row[m]}
    winner = min(sizes, key=sizes.__getitem__)
    _require(winner == row["method"])
    _require(sizes[winner] + 1 == int(row["bytes"]))
    return sizes[winner]


def _require(ok: object) -> None:
    if not ok:
        raise ValueError("Inconsistent experimental records")


def main() -> None:
    """Validate the records and report totals and paired outcomes."""
    files = _read("results.csv")
    trees = _read("tree.csv")
    earlier = _read("../multiple/comparison.csv", "file")
    prior = _read("prior.csv")
    extended = _read("followup.csv")
    graphs = _read("graph.csv")
    key = _read("holdout/key.csv", "file")
    _require(len(earlier) == 41)
    _require(len(prior) == 24)
    _require(files.keys() == trees.keys() == earlier.keys() | prior.keys())
    _require(len(files) == 65)
    _require(extended.keys() == graphs.keys() == prior.keys())
    _require({Path(f).name for f in prior} == key.keys())
    for name, row in files.items():
        _check_archive(row)
        t = trees[name]
        _require(t["packed"] == row["packed"])
        _require(t["full"] == row["tree"])
        _require(int(t["full"]) <= int(t["original_tree"]) <= int(t["residual"]))
        _require(int(t["full"]) <= int(t["labels_unsplit"]) <= int(t["residual"]))
        _require(int(t["residual"]) <= int(t["single"]) <= int(t["packed"]))
        _require(int(t["full"]) <= int(t["tree_without_refinement"]))
        _require(int(t["split_bytes"]) == 6 * (int(t["leaves"]) - 1))
        if name in earlier:
            _require(row["adaptive"] == earlier[name]["adaptive"])
        else:
            other = extended[name]
            _check_archive(other)
            _require(all(row[m] == other[m] for m in ("packed", "tree", "adaptive")))
            _require(row["ordinal"] == row["graph"] == "")
            _require(other["ordinal"])
            _require(other["graph"] == graphs[name]["bytes"])
            _require(
                bool(other["graph"])
                == (16 * int(graphs[name]["records"]) <= int(graphs[name]["pairs"]))
            )

    _report(files, earlier, prior, extended, key)


type Records = dict[str, dict[str, str]]


def _report(
    files: Records, earlier: Records, prior: Records, extended: Records, key: Records
) -> None:
    trees = _read("tree.csv")

    def group(f: str) -> str:
        return key[Path(f).name]["numbering"] if f in prior else "development"

    for label in ("development", "original", "shuffled", "both"):
        names = [
            f for f in files if (f in prior if label == "both" else group(f) == label)
        ]
        print(label, len(names), Counter(files[f]["method"] for f in names))
        old = []
        new = []
        for f in names:
            row = files[f]
            old.append(
                int(earlier[f]["best_final"])
                if f in earlier
                else min(
                    int(row["adaptive"]),
                    *(int(x) for m, x in prior[f].items() if m != "input"),
                )
            )
            new.append(min(int(row["adaptive"]), int(row["tree"])))
        print(
            "Seven prior searches, general selector, wins/ties/losses",
            sum(old),
            sum(new),
            tuple(
                sum((a > b) - (a < b) == i for a, b in zip(old, new, strict=True))
                for i in (1, 0, -1)
            ),
        )
        for opt in ("original_tree", "labels_unsplit", "tree_without_refinement"):
            improved = [f for f in names if int(trees[f][opt]) > int(trees[f]["full"])]
            print(
                opt,
                len(improved),
                "still smaller with adaptive available",
                sum(
                    int(trees[f]["full"]) < int(files[f]["adaptive"]) for f in improved
                ),
            )
        if label != "development":
            print(
                "Including tag, before and after follow-up",
                *(
                    sum(int(data[f]["bytes"]) for f in names)
                    for data in [files, extended]
                ),
                Counter(extended[f]["method"] for f in names),
            )
    cases = {(k["case"], k["numbering"]): "tmp/fc-holdout/" + f for f, k in key.items()}
    for case in sorted({c for c, _ in cases}):
        pair = [cases[(case, g)] for g in ("original", "shuffled")]
        print(case, *(data[f]["bytes"] for data in (files, extended) for f in pair))


if __name__ == "__main__":
    main()
