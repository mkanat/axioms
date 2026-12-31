"""Give the writer only a prefix and evaluate against one independent utterance."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import batched
from multiprocessing import get_context
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import END, Index
from ai.training.completion.run import complete
from ai.training.corpus.prepare import number
from ai.training.utterances.observe import DATA, MARKS, workspace
from ai.training.utterances.run import Openings, reply, spell, tables

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.utterances.observe import Words

RULES = (
    "copy",
    "repeat",
    "both",
    "one",
    "oneway",
    "common",
    "bridge",
    "distance",
    "before",
    "swap",
    "walk",
    "early_copy",
    "early",
    "late_copy",
    "late",
    "active_copy",
    "active",
    "tiebreak_copy",
    "tiebreak",
)
OTHER = ("close", "nearest")


class Trial(NamedTuple):
    """One utterance with hidden words following a fixed-width prompt."""

    uid: int
    group: int
    owner: str
    prompt: str
    target: str


def panel(split: str, width: int) -> list[Trial]:
    """Keep one eligible utterance per component, then one per distinct prefix."""
    first: dict[int, tuple[int, Trial]] = {}
    with (
        (DATA / f"{split}.txt").open(encoding="utf-8") as rows,
        (DATA / f"{split}.ids").open(encoding="utf-8") as ids,
        (DATA / f"{split}.owners").open(encoding="utf-8") as owners,
        (DATA / f"{split}.groups").open(encoding="utf-8") as groups,
    ):
        candidates = Counter[str]()
        for row, label, owner, component in zip(rows, ids, owners, groups, strict=True):
            words = row.casefold().split()
            if (
                len(words) <= width + 1
                or words[-1] not in MARKS
                or not all(w[0].isalnum() for w in words[:-1])
            ):
                continue
            uid, group = int(label), int(component)
            prompt = " ".join(words[:width])
            candidates[prompt] += 1
            rank = number(f"utterance {uid}")
            target = " ".join(words[width:])
            if group not in first or rank < first[group][0]:
                first[group] = rank, Trial(uid, group, owner.strip(), prompt, target)
    unique: dict[str, Trial] = {}
    for _, item in sorted(first.values()):
        unique.setdefault(item.prompt, item)
    print(
        split,
        width,
        "eligible",
        candidates.total(),
        "components",
        len(first),
        "distinct",
        len(unique),
        flush=True,
    )
    return list(unique.values())


def predict(
    book: Index, visible: list[tuple[int, str]], width: int, folder: Path
) -> Iterator[dict[str, str]]:
    """Do not pass any answer, source metadata or completion length to the rules."""
    changes = tables(folder)
    codes: list[Words] = [tuple(book.encode(p.split())) for _, p in visible]
    openings = Openings(book, codes, width)
    for (uid, prompt), prefix in zip(visible, codes, strict=True):
        choice = changes.select(openings.rows(prefix))
        output = {"uid": str(uid), "prompt": prompt}
        if choice is None:
            output.update(
                dict.fromkeys(
                    ("row", "active_row", "at", "sources", "support", "ties"), ""
                )
            )
            output.update(dict.fromkeys(RULES, ""))
        else:
            row = choice.chosen
            output.update(
                row=str(row.row),
                active_row=str(choice.active.row),
                at=str(row.at),
                sources=str(choice.sources),
                support=str(choice.support),
                ties=str(choice.tied),
            )
            tails = reply(changes, choice, width)
            output.update({name: spell(book, tails[name]) for name in RULES})
        yield output


def baselines(book: Index, visible: list[tuple[int, str]]) -> Iterator[dict[str, str]]:
    """Apply the existing next-position and closing rules to the same inputs."""
    for uid, prompt in visible:
        result = {"uid": str(uid), "prompt": prompt}
        for method in OTHER:
            steps = complete(book, prompt.split(), method, 16)
            result[method] = spell(book, tuple(s.word for s in steps if s.word != END))
        yield result


def batch(query: tuple[Path, tuple[tuple[int, str], ...]]) -> list[dict[str, str]]:
    """Share the same read-only occurrence files between independent batches."""
    path, visible = query
    return list(baselines(Index(path), list(visible)))


def earlier_rules(
    path: Path, visible: list[tuple[int, str]], workers: int
) -> Iterator[dict[str, str]]:
    """Keep original prompt order when running several CPU workers."""
    if workers == 1:
        yield from baselines(Index(path), visible)
    else:
        jobs = ((path, chunk) for chunk in batched(visible, 500))
        with ProcessPoolExecutor(
            max_workers=workers, mp_context=get_context("spawn")
        ) as pool:
            for result in pool.map(batch, jobs):
                yield from result


def evaluate(
    split: str, width: int, limit: int, workers: int, *, without_ck: bool
) -> None:
    """Write predictions and report exact first attempts with no retries."""
    data, folder = workspace(without_ck=without_ck)
    items = panel(split, width)
    if limit:
        items = items[:limit]
    prompts = [(q.uid, q.prompt) for q in items]
    earlier = workers > 0
    rules = OTHER if earlier else RULES
    path = data / "index"
    records = (
        earlier_rules(path, prompts, workers)
        if earlier
        else predict(Index(path), prompts, width, folder)
    )
    suffix = "-earlier" if earlier else ""
    if limit:
        suffix += f"-{limit}"
    dest = folder / f"{split}-{width}{suffix}.tsv"
    totals: Counter[str] = Counter()
    with dest.open("w", encoding="utf-8") as stream:
        for i, (q, output) in enumerate(zip(items, records, strict=True), 1):
            if i == 1:
                print(*output, sep="\t", file=stream)
            print(*output.values(), sep="\t", file=stream)
            for name in rules:
                totals[name] += q.target == output[name]
            if i % 5000 == 0:
                print(i, flush=True)
                stream.flush()
    print(dest, len(items), dict(totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--width", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--earlier", action="store_true")
    parser.add_argument("--without-ck", action="store_true")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    evaluate(
        args.split,
        args.width,
        args.limit,
        args.workers if args.earlier else 0,
        without_ck=args.without_ck,
    )
