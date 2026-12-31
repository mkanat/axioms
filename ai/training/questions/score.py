"""Score complete opposing forms with request, agreement and coverage counts."""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.discover import VARIANTS
from ai.training.questions.panel import HERE, WORK, fingerprint
from ai.training.questions.revision import SIZES as REVISION
from ai.training.questions.study import authored

if TYPE_CHECKING:
    from collections.abc import Iterator


def references(split: str) -> dict[str, tuple[str, str]]:
    """Load digests only, duplicating the sole reference for single-writer splits."""
    result: dict[str, tuple[str, str]] = {}
    if split in {"changes", "series"}:
        records = list(authored(split))
        for i, row in enumerate(records):
            answer = fingerprint(records[i ^ 1].text)
            result[row.uid] = (answer, answer)
    else:
        for line in (HERE / f"{split}.tsv").read_text(encoding="utf-8").splitlines():
            uid, *values = line.split("\t")
            expected = 1 if split == "dev" else 2
            if (
                len(values) != expected
                or uid in result
                or not uid
                or any(
                    value != "-" and not re.fullmatch(r"[0-9a-f]{64}", value)
                    for value in values
                )
            ):
                raise ValueError(f"Invalid reference for {uid}")
            result[uid] = values[0], values[-1]
    return result


class Request(NamedTuple):
    """One attempt at producing an independent rewrite."""

    row: dict[str, str]
    a: str
    b: str

    @property
    def accepted(self) -> bool:
        """Check whether all writers named the same conventional change."""
        return self.a != "-" and self.a == self.b

    @property
    def rejected(self) -> bool:
        """Check whether all writers declined the request."""
        return self.a == self.b == "-"

    def matches(self, method: str = "again", expected: str = "") -> bool:
        """Require an exact match including End. Count abstentions as misses."""
        if expected:
            key = expected
        elif self.accepted:
            key = self.a
        else:
            return False
        return fingerprint(tuple(tokenize(self.row[method]).split())) == key


def scores(split: str, variant: str = "full") -> list[Request]:
    """Check that the output set has the same IDs and cardinality as the keys."""
    keys = references(split)
    with (WORK / f"{variant}-{split}.tsv").open(encoding="utf-8", newline="") as src:
        rows = [
            Request(r, *keys.pop(r["uid"])) for r in csv.DictReader(src, delimiter="\t")
        ]
    if keys:
        raise ValueError("Missing predictions")
    return rows


def directions(items: list[Request]) -> Iterator[tuple[str, list[Request]]]:
    """Score the directions separately."""
    for direction in ("ask", "tell"):
        yield direction, [q for q in items if q.row["direction"] == direction]


def methods(items: list[Request]) -> Iterator[str]:
    """Ignore the five columns that describe the source."""
    yield from list(items[0].row)[5:]


def metrics(items: list[Request], method: str, original: set[str]) -> dict[str, int]:
    """Count paired gains and losses against the fixed primary output."""
    accepted = [q for q in items if q.accepted]
    hits = {q.row["uid"] for q in accepted if q.matches(method)}
    rejected = [q for q in items if q.rejected]
    return {
        "all": len(items),
        "output": sum(bool(q.row[method]) for q in items),
        "agreed": len(accepted),
        "tried": sum(bool(q.row[method]) for q in accepted),
        "exact": len(hits),
        "primary_only": len(original - hits),
        "alternative_only": len(hits - original),
        "rejected": len(rejected),
        "false_offer": sum(bool(q.row[method]) for q in rejected),
        "a_writes": sum(q.a != "-" for q in items),
        "a_exact": sum(q.matches(method, q.a) for q in items),
        "b_writes": sum(q.b != "-" for q in items),
        "b_exact": sum(q.matches(method, q.b) for q in items),
    }


def changes(items: list[Request]) -> None:
    """Require both members of each change to track the input."""
    for method in methods(items):
        grouped: dict[str, Counter[str]] = defaultdict(Counter)
        for q in items:
            grouped[q.row["owner"]][q.row["component"]] += q.matches(method)
        print(
            method,
            "\t".join(
                f"{label} members {sum(g.values())}/{2 * len(g)}, both {sum(n == 2 for n in g.values())}/{len(g)}"
                for label, g in grouped.items()
            ),
            "pairs",
            sum(n == 2 for g in grouped.values() for n in g.values()),
        )


def strata(primary: list[Request]) -> list[dict[str, str | int]]:
    """Compare the four predefined challenges separately."""
    output: list[dict[str, str | int]] = []
    pieces = primary.copy()
    for label, n in REVISION.items():
        subset, pieces = pieces[:n], pieces[n:]
        base = {q.row["uid"] for q in subset if q.matches()}
        for method in methods(subset):
            output.append(
                {
                    "variant": label,
                    "direction": subset[0].row["direction"],
                    "method": method,
                    **metrics(subset, method, base),
                }
            )
    return output


def summarize(split: str) -> None:
    """Write paired scores, including all variants of the same source sample."""
    primary = scores(split)
    output = strata(primary) if split == "revision" else []
    for variant in (
        ("full",) if split in {"challenge", "revision", "series", "fresh"} else VARIANTS
    ):
        cases = scores(split, variant)
        for first, other in zip(primary, cases, strict=True):
            for key in ("uid", "owner", "direction", "component", "source"):
                if first.row[key] != other.row[key]:
                    raise ValueError(f"Unpaired controls at {key}")
        for direction, rows in directions(cases):
            base = {
                q.row["uid"]
                for q in primary
                if q.row["direction"] == direction and q.matches()
            }
            print(split, direction, variant)
            for method in methods(rows):
                if (
                    split == "fresh"
                    and direction == "ask"
                    and method not in {"joint", "again", "checked", "pooled", "letters"}
                ):
                    continue
                if variant != "full" and method not in {"joint", "again"}:
                    continue
                record = {
                    "variant": variant,
                    "direction": direction,
                    "method": method,
                    **metrics(rows, method, base),
                }
                output.append(record)
                if method == "again":
                    print("primary", record)
                    for ck in (True, False):
                        sample = [q for q in rows if (q.row["owner"] == "CK") == ck]
                        print(
                            "CK" if ck else "other",
                            len(sample),
                            sum(q.accepted for q in sample),
                            sum(q.matches() for q in sample),
                        )
            if split in {"changes", "series"} and variant == "full":
                changes(rows)
    with (HERE / f"{split}-scores.tsv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, list(output[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "splits",
        nargs="+",
        choices=["dev", "test", "changes", "challenge", "revision", "series", "fresh"],
    )
    for name in parser.parse_args().splits:
        summarize(name)
