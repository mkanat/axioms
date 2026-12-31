"""Audit repetition across a masked answer and withdraw entire training rows."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.long_origins.audit import records
from ai.training.long_origins.origins import document_ends, select, witnesses
from ai.training.long_origins.study import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.completion.run import Evidence

HERE = Path(__file__).parent
type Trace = dict[str, str]


def trials(folder: Path, sample: str) -> Iterator[tuple[Trace, list[str]]]:
    """Rejoin the original deduplicated prompts to their hidden right context."""
    saved = {(row["doc"], row["prompt"]): row for row in records(OUT / f"{sample}.txt")}
    width = 12 if sample == "starts" else 16
    with (
        (folder / "test.txt").open(encoding="utf-8") as lines,
        (folder / "test.ids").open(encoding="utf-8") as ids,
    ):
        for doc, line in zip(ids, lines, strict=True):
            words = line.casefold().split()
            offsets = (
                range(13, len(words), 17)
                if sample == "wiki"
                else [0 if sample == "starts" else 24]
            )
            for start in offsets:
                pos = start + width
                key = (doc.rstrip(), " ".join(words[start:pos]))
                row = saved.pop(key, None)
                if row is None:
                    continue
                if row["target"] != (words[pos] if pos < len(words) else ""):
                    raise ValueError("Trace and source disagree")
                yield row, words[pos + 1 : pos + 17]
    if saved:
        raise ValueError("Missing original trial")


@dataclass
class Match:
    """Only the words outside the masked position determine membership."""

    longest: int = 0
    balanced: bool = False
    rows: set[int] = field(default_factory=set)
    centers: set[int] = field(default_factory=set)


def find(index: Index, left: list[int], right: list[int]) -> Match:
    """Check every training location matching four left and one right token."""
    result = Match()
    if len(left) < 4 or not right or min(*left[-4:], right[0]) <= 0:
        return result
    # Use the rarer of the two triples in the required four-token ending.
    near = index.witnesses(left, 3)
    far = index.witnesses(left[:-1], 3)
    if len(near) <= len(far):
        positions, step, missing = near, 1, -4
    else:
        positions, step, missing = far, 2, -1
    t = index.text
    stop = len(t)
    for end in positions:
        pos = end + step
        if (
            pos + 1 >= stop
            or t[pos + missing] != left[missing]
            or t[pos] == 0
            or t[pos + 1] != right[0]
        ):
            continue
        before, after = 4, 1
        while (
            before < len(left)
            and pos > before
            and t[pos - before - 1] == left[-before - 1]
        ):
            before += 1
        while (
            after < len(right)
            and pos + after + 1 < stop
            and t[pos + after + 1] == right[after]
        ):
            after += 1
        if before + after >= 8:
            result.longest = max(result.longest, before + after)
            result.balanced |= after >= 4
            result.rows.add(index.row(pos))
            result.centers.add(t[pos])
    return result


def scan(index: Index, folder: Path, sample: str) -> set[int]:
    """Union all matching paragraphs, even when both rules originally agreed."""
    omitted: set[int] = set()
    with (OUT / f"{sample}.overlap").open("w", encoding="utf-8") as stream:
        print(
            "doc",
            "prompt",
            "after",
            "longest",
            "balanced",
            "same",
            sep="\t",
            file=stream,
        )
        for i, (trace, right) in enumerate(trials(folder, sample), 1):
            left = index.encode(trace["prompt"].split())
            match = find(index, left, index.encode(right))
            omitted.update(match.rows)
            same = index.ids.get(trace["target"]) in match.centers
            print(
                trace["doc"],
                trace["prompt"],
                len(right),
                match.longest,
                int(match.balanced),
                int(same),
                sep="\t",
                file=stream,
            )
            if i % 5000 == 0:
                print("scan", sample, i, len(omitted), flush=True)
    (OUT / f"{sample}.omit").write_text(
        " ".join(map(str, sorted(omitted))), encoding="utf-8"
    )
    print("omit", sample, len(omitted), flush=True)
    return omitted


def groups(match: Trace) -> Iterator[str]:
    """Report nested thresholds, the complement, and amounts of right evidence."""
    length = int(match["longest"])
    yield "all"
    if int(match["after"]) < 4:
        yield "short"
    else:
        if length < 8:
            yield "clear8_with4"
        if not int(match["balanced"]):
            yield "clear4x4_with4"
    if length < 8:
        yield "clear8"
    for width in (8, 10, 12, 16):
        if length >= width:
            yield f"match{width}"
    if int(match["balanced"]):
        yield "match4x4"
    if int(match["same"]):
        yield "identical8"


FIELDS = (
    "cases",
    "answered",
    "alpha",
    "local",
    "veto",
    "switches",
    "wins",
    "losses",
    "alpha_wins",
    "alpha_losses",
)


def tally(counts: Counter[str], row: Trace, old: str | None, new: str | None) -> None:
    """Score one pair of guesses, including joint abstentions."""
    target = row["target"]
    changed = old != new
    win = changed and new == target
    loss = changed and old == target
    counts["cases"] += 1
    counts["answered"] += old is not None
    counts["alpha"] += target.isalpha()
    counts["local"] += old == target
    counts["veto"] += new == target
    counts["switches"] += changed
    counts["wins"] += win
    counts["losses"] += loss
    counts["alpha_wins"] += win and target.isalpha()
    counts["alpha_losses"] += loss and target.isalpha()


def shifted(rows: list[Evidence], removed: set[int]) -> set[int]:
    """Move deletions halfway around witness lists with identical local scores."""
    if not removed:
        return set()
    scores: dict[int, list[int]] = defaultdict(list)
    for obs in rows:
        scores[obs.row].append(obs.aligned)
    groups: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for row, values in scores.items():
        groups[tuple(sorted(values))].append(row)
    return {
        group[(j + len(group) // 2) % len(group)]
        for group in groups.values()
        for j, row in enumerate(group)
        if row in removed
    }


def withdrawal(
    index: Index,
    ends: list[int],
    words: list[int],
    omit: set[int],
    audit: Counter[str] | None = None,
) -> Iterator[tuple[str, str | None, str | None]]:
    """Replay the same sampling with and without the real deletion locations."""
    rows = witnesses(index, words)
    actual = {obs.row for obs in rows if obs.row in omit}
    other = shifted(rows, actual)
    if audit is not None:
        audit["affected"] += bool(actual)
        audit["different"] += actual != other
        audit["dropped"] += len(actual)
        audit["common"] += len(actual & other)

    def choices(drop: set[int]) -> tuple[str | None, str | None]:
        kept = [obs for obs in rows if obs.row not in drop]
        decisions = select(index, ends, words, kept)
        if not decisions:
            return None, None
        return index.words[decisions["nearest"].word], index.words[
            decisions["veto"].word
        ]

    first = choices(actual)
    second = first if actual == other else choices(other)
    yield "withdrawn", *first
    yield "shifted", *second


def replay(index: Index, ends: list[int], sample: str, omit: set[int]) -> list[str]:
    """Remove the same training paragraphs for all prompts and both methods."""
    by_group: dict[str, dict[str, Counter[str]]] = defaultdict(
        lambda: defaultdict[(str, Counter[str])](Counter)
    )
    audit: Counter[str] = Counter()
    original = records(OUT / f"{sample}.txt")
    screened = records(OUT / f"{sample}.overlap")
    for i, (row, match) in enumerate(zip(original, screened, strict=True), 1):
        if (row["doc"], row["prompt"]) != (match["doc"], match["prompt"]):
            raise ValueError("Trace and screen differ")
        old, new = (
            row[key].rsplit("|", 2)[0] if row[key] != "-" else None
            for key in ("nearest", "veto")
        )
        doc = row["doc"]
        for group in groups(match):
            tally(by_group[group][doc], row, old, new)
        words = index.encode(row["prompt"].split())
        subset = "match8" if int(match["longest"]) else "clear8"
        for control, local, vote in withdrawal(index, ends, words, omit, audit):
            tally(by_group[control][doc], row, local, vote)
            tally(by_group[f"{control}_{subset}"][doc], row, local, vote)
        if i % 5000 == 0:
            print("replay", sample, i, flush=True)
    print("controls", sample, dict(audit), flush=True)
    table = []
    with (OUT / f"{sample}.passages").open("w", encoding="utf-8") as output:
        print("group", "document", *FIELDS, sep="\t", file=output)
        for group, docs in sorted(by_group.items()):
            total: Counter[str] = Counter()
            for doc, counts in docs.items():
                print(group, doc, *(counts[k] for k in FIELDS), sep="\t", file=output)
                total.update(counts)
            diffs = [r["wins"] - r["losses"] for r in docs.values()]
            signs = [
                sum(x > 0 for x in diffs),
                diffs.count(0),
                sum(x < 0 for x in diffs),
            ]
            values = [
                sample,
                group,
                str(len(omit)),
                *(str(total[k]) for k in FIELDS),
                *map(str, signs),
            ]
            table.append("\t".join(values))
    return table


def main() -> None:
    """Build a fixed training exclusion list per corpus, then replay trials."""
    header = (
        "sample",
        "group",
        "matching_rows_in_corpus",
        *FIELDS,
        "better",
        "tied",
        "worse",
    )
    lines: list[str] = ["\t".join(header)]
    for corpus, samples in (("wiki", ("wiki",)), ("pg19", ("starts", "interior"))):
        folder = ROOT / corpus
        index = Index(folder / "index")
        ends = document_ends(corpus, index)
        omit: set[int] = set()
        for name in samples:
            omit.update(scan(index, folder, name))
        for name in samples:
            lines.extend(replay(index, ends, name, omit))
        del index
    (HERE / "passages.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
