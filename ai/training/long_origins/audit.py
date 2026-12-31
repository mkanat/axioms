"""Check every veto against the entire index and summarize matched changes."""

from __future__ import annotations

from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import END, ROOT, Index
from ai.training.completion.run import aligned_rows
from ai.training.long_origins.origins import METHODS, document_ends
from ai.training.long_origins.study import FIELDS, OUT, SIZES

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
DIAGNOSTICS = (
    "recovered",
    "recovered_wins",
    "recovered_losses",
    "one",
    "one_kept",
    "one_missed",
)


def records(path: Path) -> Iterator[dict[str, str]]:
    """Preserve literal quotation marks in space-tokenized text."""
    with path.open(encoding="utf-8") as data:
        fields = next(data).rstrip("\n").split("\t")
        for line in data:
            yield dict(zip(fields, line.rstrip("\n").split("\t"), strict=True))


def present(index: Index, prefix: list[int], word: int) -> bool:
    """Check every occurrence, including row endings omitted by Index.contains."""
    if word != END:
        return index.contains([*prefix, word])
    phrase = array("I", prefix)
    return any(
        index.text[pos + 1] == END
        and index.text[pos + 1 - len(prefix) : pos + 1] == phrase
        for pos in index.witnesses(prefix, 3)
    )


def occurrences(index: Index, prefix: list[int], word: int) -> int:
    """Count exact prefix and next-Mass agreements in the original sample."""
    phrase = array("I", prefix)
    return sum(
        index.text[obs.pos - len(prefix) : obs.pos] == phrase
        for obs in aligned_rows(index, prefix[-3:], set())
        if obs.word == word
    )


def retained(index: Index, row: dict[str, str], counts: Counter[str]) -> None:
    """Separate local choices that survived by just one sampled occurrence."""
    alternative, extra, _ = row["run"].rsplit("|", 2)
    local = row["nearest"].rsplit("|", 2)[0]
    if local == alternative:
        return
    width = int(extra.split(",")[-1])
    prefix = index.encode(row["prompt"].split()[-width:])
    matches = occurrences(index, prefix, index.ids[local])
    if not matches:
        raise ValueError("Retained local choice lacks a witness")
    if matches == 1:
        counts["one"] += 1
        counts["one_kept"] += local == row["target"]
        counts["one_missed"] += alternative == row["target"]


def audit(index: Index, ends: list[int], name: str) -> dict[str, Counter[str]]:
    """Verify each replacement jointly in both source rows. Audit sampling."""
    by_doc: dict[str, Counter[str]] = defaultdict(Counter)
    for row in records(OUT / f"{name}.txt"):
        if row["veto"] == row["nearest"]:
            if row["run"] != row["nearest"]:
                retained(index, row, by_doc[row["doc"]])
            continue
        new, extra, support = row["veto"].rsplit("|", 2)
        old = row["nearest"].rsplit("|", 2)[0]
        left, right = map(int, support.split(","))
        width = int(extra.split(",")[-1])
        prompt = index.encode(row["prompt"].split()[-width:])
        phrase = array("I", [*prompt, index.ids[new]])
        if old == new or right < ends[bisect_right(ends, left)]:
            raise ValueError("Replacement lacks cross-document support")
        for witness in (left, right):
            start, stop = index.starts[witness : witness + 2]
            if not any(
                index.text[i : i + len(phrase)] == phrase
                for i in range(start, stop - len(phrase) + 1)
            ):
                raise ValueError("Witness does not attest the entire Collection")
        counts = by_doc[row["doc"]]
        counts["changed"] += 1
        if present(index, prompt, index.ids[old]):
            if occurrences(index, prompt, index.ids[old]):
                raise ValueError("A sampled witness should have kept the local Mass")
            counts["recovered"] += 1
            counts["recovered_wins"] += new == row["target"]
            counts["recovered_losses"] += old == row["target"]
    return by_doc


def samples() -> Iterator[tuple[str, dict[str, Counter[str]]]]:
    """Hold one index at a time while checking each split."""
    for corpus, names in (("pg19", ("dev", "starts", "interior")), ("wiki", ("wiki",))):
        index = Index(ROOT / corpus / "index")
        ends = document_ends(corpus, index)
        for name in names:
            yield name, audit(index, ends, name)
        del index


def report() -> None:
    """Retain method totals and document-level counts for the primary rule."""
    fields = (*SIZES, *FIELDS)
    with StringIO() as summary, StringIO() as docs:
        print(
            "sample",
            "method",
            *fields,
            "better",
            "even",
            "worse",
            sep="\t",
            file=summary,
        )
        print("sample", "doc", *fields, *DIAGNOSTICS, sep="\t", file=docs)
        for name, checked in samples():
            totals: dict[str, Counter[str]] = defaultdict(Counter)
            for row in records(OUT / f"{name}.tsv"):
                method, doc = row["method"], row["doc"]
                values = {key: int(row[key]) for key in fields}
                totals[method].update(values)
                diff = values["wins"] - values["losses"]
                totals[method][
                    "better" if diff > 0 else "even" if diff == 0 else "worse"
                ] += 1
                if method == "veto":
                    counts = checked.setdefault(doc, Counter())
                    if counts["changed"] != values["changed"]:
                        raise ValueError("Witness count differs from evaluation")
                    print(
                        name,
                        doc,
                        *values.values(),
                        *(counts[k] for k in DIAGNOSTICS),
                        sep="\t",
                        file=docs,
                    )
            for method in METHODS:
                counts = totals[method]
                if (
                    counts["hits"] - totals["nearest"]["hits"]
                    != counts["wins"] - counts["losses"]
                ):
                    raise ValueError("Paired and absolute totals disagree")
                if (
                    counts["alpha_hits"] - totals["nearest"]["alpha_hits"]
                    != counts["alpha_wins"] - counts["alpha_losses"]
                ):
                    raise ValueError("Alphabetic totals disagree")
                print(
                    name,
                    method,
                    *(counts[k] for k in (*fields, "better", "even", "worse")),
                    sep="\t",
                    file=summary,
                )
        (HERE / "results.tsv").write_text(summary.getvalue(), encoding="utf-8")
        (HERE / "documents.tsv").write_text(docs.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    report()
