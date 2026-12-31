"""Leave the withheld part of each paragraph out of the writer's files."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize

HERE = Path(__file__).parent
BASE = ROOT / "descriptions"
WORK = BASE / "expand"
CUTS = (0, 2, 8)
type Words = tuple[str, ...]
type Ids = tuple[int, ...]


def index(*, pilot: bool = False) -> Path:
    """Reuse precisely the training pairs available to the reverse experiment."""
    return BASE / "write" / ("pilot" if pilot else "") / "index"


def work(*, pilot: bool = False) -> Path:
    """Use independent tables for a small rehearsal."""
    return WORK / ("pilot" if pilot else "")


class Request(NamedTuple):
    """Keep only visible spellings and an opaque address."""

    key: str
    description: Words
    opening: Words


def articles(
    source: Path, split: str, cut: int, limit: int | None = None
) -> list[Request]:
    """Use a fixed number of positions, including the last one if it lands exactly there."""
    if cut < 0:
        raise ValueError("Negative cut")
    out: list[Request] = []
    with (
        (source / f"{split}.clean.txt").open(encoding="utf-8") as names,
        (source / f"{split}.first.txt").open(encoding="utf-8") as prose,
    ):
        for page, (short, line) in enumerate(zip(names, prose, strict=True)):
            if limit is not None and page >= limit:
                break
            given = tuple(short.casefold().split())
            # Discard everything beyond the cut before assigning IDs.
            shown = tuple(line.casefold().split(maxsplit=cut)[:cut])
            if given and line.strip() and len(shown) == cut:
                out.append(Request(str(page), given, shown))
    return out


def invented() -> list[Request]:
    """Use fresh names, treating their length as given."""
    out = []
    for name in ("authored", "contrasts"):
        for row in (
            (HERE / "prompts" / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
        ):
            code, title, a, b, _ = row.split("\t")
            opening = tuple(tokenize(title).casefold().split())
            for side, phrase in zip(("a", "b"), (a, b), strict=True):
                out.append(
                    Request(
                        code + side, tuple(tokenize(phrase).casefold().split()), opening
                    )
                )
    return out


def competing(entries: list[Request]) -> dict[int, int]:
    """Pair once per article without reusing a previous partner in a different gap."""
    swaps: dict[int, int] = {}
    left = list(range(len(entries)))
    for n in range(1, 7):
        table: dict[tuple[Words, Words], list[int]] = defaultdict(list)
        for i in left:
            d = entries[i].description
            if len(d) <= n:
                continue
            for a in range(len(d) - n + 1):
                prior = table[(d[:a], d[a + n :])]
                while prior and prior[-1] in swaps:
                    prior.pop()
                if prior and entries[prior[-1]].description != d:
                    j = prior.pop()
                    swaps[i] = j
                    swaps[j] = i
                    break
            else:
                for a in range(len(d) - n + 1):
                    table[(d[:a], d[a + n :])].append(i)
        left = [i for i in left if i not in swaps]
    return swaps


def save(
    vocabulary: Path, entries: list[Request], dest: Path, *, swap: bool = False
) -> None:
    """Prepare one writer input, using only the strings available to it."""
    dest.mkdir(exist_ok=True, parents=True)
    with vocabulary.open(encoding="utf-8") as stream:
        ids = {s.rstrip("\n"): i for i, s in enumerate(stream)}
    if ids.get("") != 0:
        raise ValueError("No End symbol")
    initial = len(ids)
    pairs = competing(entries) if swap else {}
    with (
        (dest / "input").open("w", encoding="ascii") as source,
        (dest / "keys").open("w", encoding="ascii") as keys,
        (dest / "swap").open("w", encoding="ascii") as control,
    ):
        for i, (key, d, p) in enumerate(entries):
            if not d:
                raise ValueError("Missing description")
            print(key, pairs.get(i, -1), file=keys)
            for given, f in (
                (d, source),
                (entries[pairs[i]].description if i in pairs else (), control),
            ):
                if not given:
                    continue
                print(
                    i,
                    len(given),
                    len(p),
                    *(ids.setdefault(w, len(ids)) for w in (*given, *p)),
                    file=f,
                )
    with (dest / "unknown").open("w", encoding="utf-8") as output:
        for word, k in ids.items():
            if k >= initial:
                print(word, file=output)
    print(
        dest,
        len(entries),
        "inputs,",
        len(pairs),
        "with an alternate,",
        len(ids) - initial,
        "fresh spellings",
        flush=True,
    )


def main() -> None:
    """Prepare the input ledgers without consulting training labels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test", "invented"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part != "dev":
        parser.error("The pilot uses only development")
    folder = work(pilot=args.pilot) / args.part
    vocab = index(pilot=args.pilot) / "words"
    if args.part == "invented":
        save(vocab, invented(), folder)
    else:
        for k in CUTS:
            rows = articles(BASE, args.part, k, 500 if args.pilot else None)
            save(vocab, rows, folder / str(k), swap=True)


if __name__ == "__main__":
    main()
