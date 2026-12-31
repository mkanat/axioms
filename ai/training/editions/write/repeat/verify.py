"""Verify the structure of a prompt file without displaying its contents."""

from __future__ import annotations

import argparse

from ai.training.editions.write.repeat.cases import AUTHORS, PROMPTS, Prompt


def issues(p: Prompt) -> list[str]:
    """Check shared wording, length, number and controlled edits."""
    errors = []
    a, x, y = p.source, p.singular, p.plural
    if len(a) != len(x) or len(a) != len(y):
        return ["Token counts differ"]
    if not a or a[0] != "you" or a.count("you") != 2:
        return ["Require initial You and exactly one later you"]
    if any(w in {"your", "yours", "yourself", "yourselves"} for w in a):
        errors.append("Avoid additional second-person words")
    if (
        a[-1] != "."
        or a.count(".") != 1
        or not all(w.isalpha() or w in {",", "."} for row in (a, x, y) for w in row)
    ):
        errors.append("Use only words, commas and a final period")
    j = a.index("you", 1)
    if "," not in a[:j] or sum(w.isalpha() for w in a[1:j]) < 10:
        errors.append("Need a separating comma and ten words between occurrences")
    if sum(w.isalpha() for w in a[j + 1 :]) < 6:
        errors.append("Need six words after the second occurrence")
    if x[0] != "thou" or y[0] != "ye":
        errors.append("Opening words must be Thou and Ye")
    if p.label == "subject":
        if (
            x[j] != "thou"
            or y[j] != "ye"
            or j + 1 >= len(x)
            or not x[j + 1].isalpha()
            or x[j + 1] == a[j + 1]
        ):
            errors.append(
                "Need thou and ye with distinct immediately following verb forms"
            )
    elif p.label != "object" or x[j] != "thee" or y[j] != "you":
        errors.append("Object needs thee and you")
    if any(
        (u != v and not (k == j + 1 and p.label == "subject")) or w != u
        for k, (u, v, w) in enumerate(zip(a, x, y, strict=True))
        if k not in {0, j}
    ):
        errors.append("Versions differ outside the requested changes")
    return errors


def verify(author: str) -> None:
    """Read one author's inputs and report all structural discrepancies."""
    lines = (PROMPTS / f"{author}.tsv").read_text(encoding="utf-8").splitlines()
    problems = []
    if len(lines) != 24:
        problems.append(f"Expected 24 rows. Found {len(lines)}")
    seen = set()
    for n, line in enumerate(lines, 1):
        if len(line.split("\t")) != 5:
            problems.append(f"Line {n} should have five tab-separated fields")
            continue
        item = Prompt.parse(line)
        if item.key != f"{author}{n:02}":
            problems.append(f"Line {n} needs its author code and two-digit number")
        if item.label != ("subject" if n <= 12 else "object"):
            problems.append(f"Line {n} has an incorrect label")
        if item.source in seen:
            problems.append(f"Line {n} repeats an earlier instruction")
        seen.add(item.source)
        problems.extend(f"Line {n}. {msg}" for msg in issues(item))
    if problems:
        raise SystemExit("\n".join(problems))
    print(author, len(lines), "controlled prompts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("author", choices=AUTHORS)
    verify(parser.parse_args().author)
