"""Check the competing positions and omission against the two independent ratings."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.audit import Lookup, normalized
from ai.training.questions.confirm import excluded
from ai.training.questions.insert_score import previous_groups
from ai.training.questions.panel import HERE, WORK
from ai.training.questions.sense import OPTIONS, report
from ai.training.questions.slots import choices, counts

if TYPE_CHECKING:
    from ai.training.questions.sense import Row
    from ai.training.questions.slots import Counts

type Sections = dict[str, list[Row]]


def audit(items: list[Row], data: Counts) -> set[str]:
    """Check prior panels, prior decisions and proximity to training inputs."""
    lookup = Lookup()
    old = previous_groups() | excluded(("insert", "support"))
    seen = set()
    for r in items:
        decisions = choices(r["term"], r["head"], data)
        if any(r[k] != v for k, v in decisions.items()):
            raise ValueError("Changed decision")
        key = normalized(r["source"])
        if r["component"] in old or key in seen:
            raise ValueError("Repeated prompt or group")
        old.add(r["component"])
        seen.add(key)
        lookup.add(key)
        lookup.add(normalized(r[r["combined"]]))
    lookup.scan()
    print("Whole inputs seen", len(seen & lookup.full), "of", len(seen))
    print(
        "Selected output in training or as part of training",
        sum(normalized(r[r["combined"]]) in lookup.contained for r in items),
    )
    repeats = lookup.contained | lookup.near
    return {r["uid"] for r in items if normalized(r["source"]) not in repeats}


def groups(items: list[Row], data: Counts, clean: set[str]) -> Sections:
    """Keep question sources, authors, terms and kinds of position evidence separate."""
    out: Sections = defaultdict(list)
    for r in items:
        word = r["term"]
        which = "ever" if word == "ever" else "others"
        old = data[(word, "", "start")] > 0
        observed = sum(data[(word, r["head"], k)] for k in ("left", "right")) > 0
        labels = [
            "all",
            r["role"],
            which,
            "CK" if r["owner"] == "CK" else "other-authors",
            f"start-{int(old)}-pair-{int(observed)}",
            "word-" + word,
            "decision-" + r["combined"],
        ]
        if r["uid"] in clean:
            labels.extend(("clean", "clean-" + which))
        if which == "ever":
            labels.append("ever-" + r["head"])
        for label in labels:
            out[label].append(r)
    return out


def ratings(r: Row, method: str) -> tuple[str, str]:
    """Look up each reader's exact displayed choice for the requested rule."""
    k = OPTIONS.index(method if method in OPTIONS else r[method])
    return r["a"][k], r["b"][k]


def accepted(r: Row, method: str) -> bool:
    """Require two judgments of form and proposition."""
    return ratings(r, method) == ("2", "2")


def result(items: list[Row], method: str, primary: set[str]) -> dict[str, str | int]:
    """Separate joint grammatical acceptance, proposition and matched changes."""
    scores = [ratings(r, method) for r in items]
    hits = {r["uid"] for r in items if accepted(r, method)}
    return {
        "method": method,
        "same": sum(a == b for a, b in scores),
        "form": sum("0" not in pair for pair in scores),
        "a": sum(a == "2" for a, b in scores),
        "b": sum(b == "2" for a, b in scores),
        "accepted": len(hits),
        "only_combined": len(primary - hits),
        "only_method": len(hits - primary),
        "different": sum(
            r["combined"] != (method if method in OPTIONS else r[method]) for r in items
        ),
    }


def tables(sections: Sections) -> None:
    """Record the number of possible successful answers as well as each procedure."""
    arms = (*OPTIONS, *choices("", "", Counter()))
    rows = []
    terms = []
    for name, items in sorted(sections.items()):
        primary = {r["uid"] for r in items if accepted(r, "combined")}
        counts = Counter(sum(accepted(r, k) for k in OPTIONS) for r in items)
        common = {
            "group": name,
            "total": len(items),
            "none": counts[0],
            "one": counts[1],
            "two": counts[2],
            "three": counts[3],
        }
        if name.startswith("word-"):
            common["group"] = name.removeprefix("word-")
            terms.append(
                {**common, **{k: sum(accepted(r, k) for r in items) for k in arms}}
            )
        else:
            rows.extend({**common, **result(items, k, primary)} for k in arms)
    for filename, table in (("slots-words", terms), ("slots-choices", rows)):
        with (HERE / f"{filename}.tsv").open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(
                out, fieldnames=list(table[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(table)


if __name__ == "__main__":
    with (WORK / "full-slots.tsv").open(encoding="utf-8", newline="") as f:
        queries = list(csv.DictReader(f, delimiter="\t"))
    report(queries, "slots")
    evidence = counts()
    tables(groups(queries, evidence, audit(queries, evidence)))
