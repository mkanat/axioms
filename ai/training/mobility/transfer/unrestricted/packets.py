"""Give related constructions to different readers, without originals or method labels."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.compose.books.generate import mapping
from ai.training.mobility.transfer.single.common import table
from ai.training.mobility.transfer.single.encode import digest
from ai.training.mobility.transfer.single.review import read_votes

from .generate import HERE, WORK, Draw, lookup, output

if TYPE_CHECKING:
    from pathlib import Path

PACKETS = 42
MARKED = 32


def allocate(n: int, keys: dict[str, tuple[str, int]], salt: str) -> list[list[str]]:
    """Balance packet lengths without ever grouping variants of one source."""
    used = defaultdict[(str, set[int])](set)
    units = [0] * n
    packs: list[list[str]] = [[] for _ in range(n)]
    for key in sorted(keys, key=lambda k: (-keys[k][1], digest(salt + k))):
        source, size = keys[key]
        i = min((j for j in range(n) if j not in used[source]), key=units.__getitem__)
        used[source].add(i)
        packs[i].append(key)
        units[i] += size + 6
    for pack in packs:
        pack.sort(key=lambda k: digest(f"order/{salt}/{k}"))
    return packs


def questions(
    *, marked: bool = False
) -> tuple[dict[str, tuple[str, int]], list[list[str]]]:
    """Use one pair of votes per distinct display and preserve duplicate draws."""
    keys = {}
    for r in table(HERE / ("marked.tsv" if marked else "draws.tsv")):
        value = (r["source"], int(r["length"]))
        if keys.setdefault(r["id"], value) != value:
            raise ValueError("display collision")
    return keys, allocate(
        MARKED if marked else PACKETS, keys, "highlighted" if marked else "initial"
    )


def displays() -> dict[str, str]:
    """Reconstruct complete anonymous texts and verify stored fingerprints."""
    records = table(HERE / "draws.tsv")
    draws = [
        Draw(
            r["panel"],
            int(r["draw"]),
            r["doc"],
            int(r["row"]),
            tuple(int(x) for x in r["edits"].split(",") if x),
        )
        for r in records
    ]
    fixed = mapping()
    originals = lookup(draws)
    shown = {}
    for r, d in zip(records, draws, strict=True):
        t = originals[(d.doc, d.number)]
        text = output(t, d.edits, fixed)
        if digest(" ".join(t))[:20] != r["source"] or digest(text)[:20] != r["id"]:
            raise ValueError(d)
        if shown.setdefault(r["id"], text) != text:
            raise ValueError("hash collision")
    return shown


def mark(shown: dict[str, str]) -> dict[str, str]:
    """Mark the same coordinates in triple changes and their original controls."""
    records = table(HERE / "draws.tsv")
    indices = {(r["panel"], r["draw"]): r["edits"] for r in records}
    new = {}
    with (HERE / "marked.tsv").open("w", encoding="utf-8") as f:
        print("panel\tdraw\tlength\tsource\tid", file=f)
        for r in records:
            panel = r["panel"]
            if (
                panel == "book"
                or (panel == "paragraph_control" and int(r["draw"]) >= 1000)
                or (panel == "raw_control" and int(r["draw"]) >= 500)
            ):
                continue
            words = shown[r["id"]].split()
            for j in indices[(panel.removesuffix("_control"), r["draw"])].split(","):
                i = int(j)
                words[i] = f"[[{words[i]}]]"
            text = " ".join(words)
            key = digest(text)[:20]
            if new.setdefault(key, text) != text:
                raise ValueError("collision")
            print(panel, r["draw"], r["length"], r["source"], key, file=f, sep="\t")
    return new


def prepare(
    packs: list[list[str]], prefix: str, shown: dict[str, str], root: Path
) -> None:
    """Write texts only under the ignored working directory."""
    root.mkdir(exist_ok=True, parents=True)
    for j, pack in enumerate(packs):
        content = "".join(
            f"{i // 10:03}.{i % 10} {shown[key]}\n" for i, key in enumerate(pack)
        )
        (root / f"{prefix}{j}").write_text(content, encoding="utf-8")
        print(prefix, j, len(pack), len(content.split()))


def initial(packs: list[list[str]], root: Path) -> dict[str, tuple[str, str, str]]:
    """Require every primary ballot and verify alignment."""
    votes = {}
    for j, pack in enumerate(packs):
        a, b = (read_votes(root / f"{who}{j}", len(pack)) for who in "ab")
        for i, (key, x, y) in enumerate(zip(pack, a, b, strict=True)):
            votes[key] = (f"{j:02}.{i:04}", x, y)
    return votes


def unresolved(
    votes: dict[str, tuple[str, str, str]], keys: dict[str, tuple[str, int]]
) -> list[list[str]]:
    """Refer every disagreement and every joint uncertainty to a new reader."""
    questions = {k: keys[k] for k, (_, a, b) in votes.items() if a != b or a == "U"}
    return allocate(8, questions, "review")


def presented(prefix: str, n: int, root: Path) -> list[list[str]]:
    """Recover the actual order seen by readers, even if earlier ballots changed."""
    packs = []
    for j in range(n):
        group = []
        for i, line in enumerate(
            (root / f"{prefix}{j}").read_text(encoding="utf-8").splitlines()
        ):
            tag, text = line.split(" ", 1)
            if tag != f"{i // 10:03}.{i % 10}":
                raise ValueError((prefix, j, i))
            group.append(digest(text)[:20])
        packs.append(group)
    return packs


def finish(
    votes: dict[str, tuple[str, str, str]],
    pending: list[list[str]],
    keys: dict[str, tuple[str, int]],
    root: Path,
    prefix: str,
) -> None:
    """Join by the exact text reviewed and record any surplus referrals."""
    required = {k for pack in pending for k in pack}
    sent = presented("r", len(pending), root)
    pool = {k: keys[k] for pack in sent for k in pack}
    if not required <= pool.keys() or allocate(len(sent), pool, "review") != sent:
        raise ValueError("Missing, duplicated or misordered referrals")
    reviews = {}
    with (HERE / (prefix + "reviews.tsv")).open("w", encoding="utf-8") as f:
        print("id\titem\tverdict\tused", file=f)
        for j, pack in enumerate(sent):
            labels = read_votes(root / f"c{j}", len(pack))
            for i, (k, v) in enumerate(zip(pack, labels, strict=True)):
                code = f"{j:02}.{i:04}"
                print(k, code, v, int(k in required), file=f, sep="\t")
                if k in required:
                    reviews[k] = (code, v)
    with (HERE / (prefix + "votes.tsv")).open("w", encoding="utf-8") as f:
        print("id\titem\ta\tb\treview\tfinal", file=f)
        for k, (item, a, b) in votes.items():
            rid, label = reviews.get(k, ("", a))
            print(k, item, a, b, rid, label, file=f, sep="\t")


def main() -> None:
    """Separate every phase of anonymous grading from the analysis."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "review", "collect"))
    parser.add_argument("--marked", action="store_true")
    args = parser.parse_args()
    root = WORK / "marked" if args.marked else WORK
    prefix = "marked-" if args.marked else ""
    if args.phase == "prepare":
        shown = displays()
        if args.marked:
            shown = mark(shown)
        prepare(questions(marked=args.marked)[1], "p", shown, root)
        return
    keys, packs = questions(marked=args.marked)
    if presented("p", len(packs), root) != packs:
        raise ValueError("Incorrect primary displays")
    votes = initial(packs, root)
    pending = unresolved(votes, keys)
    if args.phase == "review":
        shown = displays()
        if args.marked:
            shown = mark(shown)
        prepare(pending, "r", shown, root)
    else:
        finish(votes, pending, keys, root, prefix)


if __name__ == "__main__":
    main()
