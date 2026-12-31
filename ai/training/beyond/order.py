"""Test sentence priorities and origin order on paired openings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.beyond.audit import audit
from ai.training.beyond.run import Attempt, Frame, Writer
from ai.training.beyond.score import rows as prior_rows
from ai.training.beyond.study import OUT, PAIRED, PANELS, Record, record, restrict

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.beyond.run import Sentence, Window, Words
    from ai.training.beyond.score import Rows

SOURCE = Path(__file__).parent
FOLDER = OUT / "order"
ARMS = ("books", "topic", "front", "fixed")
AUTHORS = ("living", "scene")
ORDERS = ("early", "late")


def inputs(panel: str) -> Iterator[tuple[str, ...]]:
    """Read the exact texts delivered by the authors."""
    for line in (SOURCE / f"{panel}.tsv").read_text(encoding="utf-8").splitlines():
        yield tuple(line.split("\t"))


def pair(a: str, b: str) -> tuple[str, str]:
    """Recover and check a single-word intervention."""
    (changed,) = [
        (u, v)
        for u, v in zip(a.casefold().split(), b.casefold().split(), strict=True)
        if u != v
    ]
    return changed


def rotation(a: str, b: str) -> bool:
    """Move the final two to five words to the front."""
    left, right = a.casefold().split(), b.casefold().split()
    return (
        left[-1] == right[-1] == "."
        and 8 <= len(left) - 1 <= 15
        and all(word.isalpha() for word in left[:-1])
        and any(left[-k - 1 : -1] + left[: -k - 1] == right[:-1] for k in range(2, 6))
    )


def cases() -> Iterator[tuple[str, str]]:
    """Validate topic disjointness, position changes and the two orderings."""
    seen = {w for panel in PAIRED for a, b in inputs(panel) for w in pair(a, b)}
    for panel in AUTHORS:
        for j, prompts in enumerate(inputs(panel)):
            a, b, c, d = prompts
            words = pair(a, b)
            if (
                words != pair(c, d)
                or words != (a.split()[1], b.split()[1])
                or not seen.isdisjoint(words)
                or not (rotation(a, c) and rotation(b, d))
            ):
                raise ValueError(f"Invalid rotation or repeated topic in {panel} {j}")
            seen.update(words)
            for k, prompt in enumerate(prompts):
                yield f"{panel}/{j:02}/{ORDERS[k // 2]}/{k % 2}", prompt


def construct(
    writer: Writer, words: Words, context: Callable[[int], Window]
) -> dict[str, Attempt]:
    """Use the identical origin and first sentence for every arm."""
    for x in writer.origins(words):
        window = context(x)
        one = writer.join(window, Frame(words, set(), set(), mobile=True), named=True)
        if one:
            break
    else:
        return {}
    frame = Frame(
        one.words[one.words.index(writer.comma) + 2 :],
        writer.distinctive(words + one.words),
        {writer.book(p) for p in one.sites},
        mobile=True,
    )
    attempts = {
        arm: Attempt(x, 0, one, writer.join(window, frame, named=False, priority=arm))
        for arm in ARMS[:-1]
    }
    two = attempts["books"].second
    fixed = (
        writer.join(
            restrict(window, writer.display(two.words)),
            replace(frame, mobile=False),
            named=False,
        )
        if two
        else None
    )
    attempts["fixed"] = Attempt(x, 0, one, fixed)
    return attempts


def study(writer: Writer) -> None:
    """Write all cases, including failures, before consulting any readings."""
    context = lru_cache(maxsize=4)(writer.context)
    samples = list(cases())
    if len(samples) != 128:
        raise ValueError("Incomplete author panel")
    FOLDER.mkdir(parents=True, exist_ok=True)
    with (FOLDER / "ledger.tsv").open("w", encoding="utf-8") as output:
        for case, prompt in samples:
            words = tuple(writer.table.encode(prompt.split()[:-1]))
            attempts = construct(writer, words, context)
            for arm in ARMS:
                attempt = attempts.get(arm, Attempt(0, 0, None))
                row = record(writer, case, prompt, arm, attempt)
                print(*row, sep="\t", file=output)
            output.flush()
            print(case, sum(bool(z.second) for z in attempts.values()), flush=True)


def rows() -> Rows:
    """Require every intervention, then check the shared first sentence."""
    path = FOLDER / "ledger.tsv"
    lines = iter(path.read_text(encoding="utf-8").splitlines())
    result: Rows = defaultdict(list)
    for case, prompt in cases():
        group = [Record(*next(lines).split("\t")) for _ in ARMS]
        if (
            any(
                (r.case, r.prompt, r.method) != (case, prompt, arm)
                for r, arm in zip(group, ARMS, strict=True)
            )
            or len({(r.x, r.first) for r in group}) != 1
        ):
            raise ValueError("Mismatched first sentence or intervention")
        original, fixed = group[0].second.split(), group[-1].second.split()
        if fixed and (
            len(original) != len(fixed) or original.index(",") != fixed.index(",")
        ):
            raise ValueError("Unmatched length")
        for row in group:
            result[row.method].append(row)
    if next(lines, None) is not None or len(result["books"]) != 128:
        raise ValueError("Wrong number of records")
    return result


def previous_sentences() -> set[str]:
    """Collect every sentence displayed in the first study."""
    return {
        text
        for panel in PANELS
        for group in prior_rows(panel).values()
        for row in group
        for text in (row.first, row.second)
        if text
    }


def overlap(writer: Writer) -> None:
    """Check against training words and sentences produced in earlier studies."""
    previous = previous_sentences()
    records = rows()
    table = writer.table
    visible = [table.encode(r.prompt.split()[:-1]) for r in records["books"]]
    print("openings found", sum(map(table.contains, visible)))
    for arm, group in records.items():
        for field in ("first", "second"):
            texts = [getattr(r, field) for r in group if r.second]
            print(arm, field, "earlier appearances", sum(t in previous for t in texts))
    audit(writer, records)


def evidence(writer: Writer, window: Window, sentence: Sentence) -> None:
    """Show the strongest recurring word and standalone support on each side."""
    table = writer.table
    k = sentence.words.index(writer.comma)
    halves = sentence.words[:k], sentence.words[k + 2 :]
    for words, site in zip(halves, sentence.sites, strict=True):
        best = max(words, key=lambda v: writer.related(window, v))
        score = writer.related(window, best)
        print(
            "    comma",
            site,
            "standalone books (cap 4)",
            len(writer.separate(words, site)),
            "strongest link",
            table.words[best] if score else "none",
            "rows",
            window.support[best] if score else "-",
            "score",
            f"{score:.6g}",
        )


def explain(writer: Writer, prompt: str) -> None:
    """Run all four methods on one opening, revealing the observed positions."""
    context = lru_cache(maxsize=4)(writer.context)
    words = tuple(writer.table.encode(prompt.rstrip(". ").split()))
    print("Candidate origins", *(writer.table.words[x] for x in writer.origins(words)))
    attempts = construct(writer, words, context)
    if not attempts:
        print("[no supported first sentence]")
        return
    start = attempts["books"]
    window = context(start.x)
    print("Chosen origin", writer.table.words[start.x])
    if start.first:
        print("First", writer.display(start.first.words))
        evidence(writer, window, start.first)
    for name, trial in attempts.items():
        if trial.second:
            print(name, writer.display(trial.second.words))
            evidence(writer, window, trial.second)
        else:
            print(name, "[no construction]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--audit", action="store_true")
    options.add_argument("--prompt")
    args = parser.parse_args()
    if args.audit:
        overlap(Writer.open())
    elif args.prompt is not None:
        explain(Writer.open(), args.prompt)
    else:
        study(Writer.open())
