"""Separate grammatical rejections from failures of meaning."""

from __future__ import annotations

from collections import Counter

from .prepare import HERE, METHODS, data, digest
from .score import read_panels


def main() -> None:
    """Apply the follow-up reading only to split G/M ballots."""
    questions, shown, controls = data()
    a, b = read_panels(shown, collect=False)
    lead = dict(row.split() for row in (HERE / "lead.tsv").read_text().splitlines())
    split = sorted(
        (k for k in shown.keys() - controls if {a[k], b[k]} == {"G", "M"}),
        key=lambda k: digest("grammar/" + k),
    )
    # Lead reading in anonymous display order, ten per block except the last.
    grades = (
        "MMGMGMMMGG"
        "MMMGMGMGMG"
        "GGUGMMGGMG"
        "MMGMMGMMMM"
        "MGMMMMMGMM"
        "MMMMMMMGMM"
        "MMGMMMMGMM"
        "GUGMMGGMMM"
        "UGMGG"
    )
    final = a | lead | dict(zip(split, grades, strict=True))
    print("method logical meaning_failure grammar_failure uncertain grammatical rate")
    for i, name in enumerate(METHODS):
        counts = Counter(
            "Y" if (k := q.answers[i]) is None else final[k] for q in questions
        )
        total = counts["Y"] + counts["M"]
        print(
            name,
            *(counts[g] for g in "YMGU"),
            total,
            f"{100 * total / len(questions):.2f}%",
        )


if __name__ == "__main__":
    main()
