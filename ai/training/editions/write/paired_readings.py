"""Compare unanimous decisions including those for the authentic references."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.editions.write.reading import (
    ARMS,
    VOTES,
    adjudicate,
    items,
    packets,
    tasks,
    votes,
)

if TYPE_CHECKING:
    from ai.training.editions.write.reading import Entry, Task

type Markers = dict[tuple[str, str, str], str]


def differences(entries: list[Entry], answers: dict[str, str]) -> Counter[str]:
    """Count disagreements exactly once per distinct display."""
    pairs: dict[tuple[str, str], list[str]] = defaultdict(list)
    for r in entries:
        pairs[(r.display.key, r.display.line)].append(answers[r.token])
    out: Counter[str] = Counter()
    for x, y in pairs.values():
        pattern = "".join("1" if u != v else "0" for u, v in zip(x, y, strict=True))
        out[pattern] += 1
    return out


def score(q: Task, labels: Markers) -> dict[str, tuple[bool, bool]]:
    """Distinguish flow and meaning together from also passing register."""
    result = {}
    for method in ARMS:
        a, b = (labels[(q.key, method, k)] for k in ("a", "b"))
        result[method] = a[:2] == b[:2] == "11", a == b == "111"
    return result


def run() -> None:
    """Check sensitivity to also accepting the reference as a paraphrase."""
    questions = list(tasks())
    entries = list(packets(list(items(questions))))
    answers = votes(VOTES)
    labels = adjudicate(entries, answers)
    changes = differences(entries, answers)
    print("disagreements", "displays", sep="\t")
    for pattern, count in sorted(changes.items()):
        print(pattern, count, sep="\t")
    table: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    for q in questions:
        results = score(q, labels)
        panel = q.group + "-" + str(q.t.q)
        for name, row in results.items():
            for key in (
                ["overall", "recognized"] if results["reference"][1] else ["overall"]
            ):
                p = table[(panel, key, name)]
                p["n"] += 1
                for i, criterion in enumerate(("both", "all")):
                    p[criterion] += row[i]
                    p[criterion + "_up"] += results["strong"][i] and not row[i]
                    p[criterion + "_down"] += row[i] and not results["strong"][i]
    columns = ("n", "both", "both_up", "both_down", "all", "all_up", "all_down")
    print("panel", "subset", "method", *columns, sep="\t")
    for k, p in table.items():
        print(*k, *(p[c] for c in columns), sep="\t")


if __name__ == "__main__":
    run()
