"""Compare changes on sources with no recorded link, hiding methods and cuts."""

from __future__ import annotations

import argparse
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.rephrase.run import preserved
from ai.training.unspaced_rewrite.learn import DATA, WORK, Source, read
from ai.training.unspaced_rewrite.score import reference, references
from ai.training.unspaced_rewrite.write import RULES, parse

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Words
    from ai.training.unspaced_rewrite.score import Reference

ARMS = ("count", "rate", "before", "supplied")
SIZE = {"ordinary": 96, "strong": 64, "linked": 32}
RATINGS = Path(__file__).with_name("ratings.tsv")


def valid(row: Words) -> bool:
    """Keep simple declarative surfaces of five through twelve original words."""
    return (
        6 <= len(row) <= 13
        and row[-1] == "."
        and all(re.fullmatch(r"[a-z]+(?:'[a-z]+)*", x) for x in row[:-1])
    )


def outputs(panel: str, cuts: str) -> Iterator[tuple[Words, dict[str, str]]]:
    """Pair each generated edit with the corresponding divided input."""
    source = Source(cuts, "full")
    with (source.folder() / f"{panel}.tsv").open(encoding="ascii") as lines:
        if tuple(next(lines).split()) != RULES:
            raise ValueError("Unexpected methods")
        for row, fields in zip(source.rows(panel), lines, strict=True):
            yield row, dict(zip(RULES, fields.rstrip().split("\t"), strict=True))


def high_rate(panel: str, truth: dict[int, Reference], excluded: set[int]) -> set[int]:
    """Find exchanges in which neither complete spelling survives."""
    rates = {
        part: p.frames / (p.first + p.second - p.frames)
        for p, _ in read(Source("inferred", "full"))
        for part in ((p.x, p.y), (p.y, p.x))
    }
    strong: set[int] = set()
    for k, (row, values) in zip(truth, outputs(panel, "inferred"), strict=True):
        if k in excluded or values["before"] == "-":
            continue
        change = parse(values["before"])
        if preserved(row, change.apply(row)):
            continue
        span: list[str] = []
        pos = 0
        for word in row:
            if change.start <= pos < change.stop:
                span.append(word)
            pos += len(word)
        if rates[(tuple(span), change.new)] >= 1 / 8:
            strong.add(k)
    return strong


def displays(
    panel: str,
    truth: dict[int, Reference],
    links: dict[int, list[int]],
    chosen: dict[int, str],
) -> tuple[list[dict[str, str]], list[str]]:
    """Assign at most one distinct answer per source to each pair of readers."""
    batches: list[dict[str, str]] = [{} for _ in ARMS]
    details: list[str] = []
    with (DATA / f"{panel}.txt").open(encoding="utf-8") as lines:
        for k, line, left, right in zip(
            truth,
            lines,
            outputs(panel, "inferred"),
            outputs(panel, "given"),
            strict=True,
        ):
            if k not in chosen:
                continue
            variants: dict[str, str] = {}
            kind = chosen[k]
            answers: dict[str, str] = {}
            if kind == "linked":
                target = min(links[k], key=lambda t: number(f"letters-target-{t}"))
                answers["reference"] = truth[target].letters
            else:
                for name in ARMS:
                    row, fields = right if name == "supplied" else left
                    field = fields["before" if name == "supplied" else name]
                    answers[name] = (
                        "" if field == "-" else "".join(parse(field).apply(row))
                    )
            for name, letters in answers.items():
                key = "-"
                if letters:
                    display = f"{line.strip()}\t{letters}"
                    key = hashlib.sha256(display.encode()).hexdigest()[:16]
                    variants[key] = display
                details.append(f"{k}\t{kind}\t{name}\t{key}")
            offset = number(f"letters-order-{k}")
            for i, key in enumerate(sorted(variants)):
                batches[(offset + i) % len(ARMS)][key] = variants[key]
    return batches, details


def sample(panel: str) -> None:
    """Select prompts independently of answers before drawing a high-rate subset."""
    truth = reference(panel)
    labels = references(panel, truth)
    excluded: set[int] = set()
    with (DATA / f"{panel}.links").open(encoding="ascii") as stream:
        for line in stream:
            excluded.update(map(int, line.split()[:2]))
    ranked = sorted(
        (k for k, item in truth.items() if valid(item.original)),
        key=lambda k: number(f"letters-source-{k}"),
    )
    ordinary = [k for k in ranked if k not in excluded]
    links = {
        k: sorted(t for t in labels[k]["D_far"] if valid(truth[t].original))
        for k in ranked
        if "D_far" in labels.get(k, {})
    }
    strong = high_rate(panel, truth, excluded)
    chosen: dict[int, str] = {}
    groups: set[int] = set()
    for kind, pool in (
        ("ordinary", ordinary),
        ("strong", [k for k in ordinary if k in strong]),
        ("linked", [k for k in ranked if links.get(k)]),
    ):
        count = 0
        for k in pool:
            if truth[k].group in groups:
                continue
            groups.add(truth[k].group)
            chosen[k] = kind
            count += 1
            if count == SIZE[kind]:
                break
        print(kind, len(pool), count)

    batches, details = displays(panel, truth, links, chosen)
    folder = WORK / f"{panel}-reading"
    folder.mkdir(exist_ok=True)
    (folder / "details.tsv").write_text("\n".join(details) + "\n", encoding="ascii")
    for i, batch in enumerate(batches):
        path = folder / f"read{i}.tsv"
        path.write_text(
            "".join(f"{k}\t{batch[k]}\n" for k in sorted(batch)), encoding="ascii"
        )
        print(path, len(batch))


def grades(path: Path) -> dict[str, int]:
    """Require one valid judgment per display."""
    result: dict[str, int] = {}
    with path.open(encoding="ascii") as lines:
        for line in lines:
            key, score = line.split()
            if key in result or score not in {"0", "1", "2", "3"}:
                raise ValueError(line)
            result[key] = int(score)
    return result


def collect() -> None:
    """Store only display hashes and paired assessments for replication."""
    folder = WORK / "test-reading"
    combined: dict[str, tuple[int, int]] = {}
    for i in range(len(ARMS)):
        batch = (folder / f"read{i}.tsv").read_text(encoding="ascii").splitlines()
        keys = {line.split()[0] for line in batch}
        a, b = (grades(folder / f"{i}{rep}.tsv") for rep in ("a", "b"))
        if (
            len(batch) != len(keys)
            or keys != a.keys()
            or keys != b.keys()
            or keys.intersection(combined)
        ):
            raise ValueError(f"Mismatch in {i}")
        combined.update({k: (a[k], b[k]) for k in keys})
    with RATINGS.open("w", encoding="ascii") as out:
        for key, (first, second) in sorted(combined.items()):
            print(key, first, second, sep="\t", file=out)


def report() -> None:
    """Score each method on every selected prompt, counting abstentions as misses."""
    with RATINGS.open(encoding="ascii") as lines:
        voted = {key: (int(a), int(b)) for key, a, b in map(str.split, lines)}
    print("Displays", len(voted), "agreement", sum(a == b for a, b in voted.values()))
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    seen: set[str] = set()
    with (WORK / "test-reading" / "details.tsv").open(encoding="ascii") as data:
        for _, kind, arm, key in map(str.split, data):
            score = counts[(kind, arm)]
            score["all"] += 1
            if key != "-":
                seen.add(key)
                a, b = voted[key]
                score["answered"] += 1
                score["English"] += min(a, b) > 0
                score["related"] += min(a, b) > 1
                score["both"] += min(a, b) == 3
                score["either"] += max(a, b) == 3
    if seen != voted.keys():
        raise ValueError("Stale rating file")
    for key, score in sorted(counts.items()):
        print(*key, dict(score))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["dev", "test", "collect", "report"])
    args = parser.parse_args()
    if args.step == "collect":
        collect()
    elif args.step == "report":
        report()
    else:
        sample(args.step)
