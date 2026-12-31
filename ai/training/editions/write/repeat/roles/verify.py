"""Check the additional paired instructions without exposing them to the writer."""

from __future__ import annotations

import argparse
from pathlib import Path

from ai.training.editions.write.repeat.cases import DATA, Prompt
from ai.training.editions.write.repeat.verify import issues

HERE = Path(__file__).parent
OUTPUT = DATA / "roles"
PROMPTS = HERE / "prompts"
AUTHORS = ("audio", "store", "court", "cafe", "studio", "field")


def verify(name: str) -> None:
    """Check the number, order and structure of the two contrasting forms."""
    lines = (PROMPTS / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
    errors = []
    seen = set()
    verbs = set()
    if len(lines) != 48:
        errors.append(f"Expected 48 lines. Found {len(lines)}")
    for n, line in enumerate(lines, 1):
        if len(line.split("\t")) != 5:
            errors.append(f"Line {n} should have five tab-separated fields")
            continue
        p = Prompt.parse(line)
        if p.key != f"{name}{n:02}":
            errors.append(f"Line {n} needs the author code and a two-digit number")
        if p.label != ("subject" if n <= 24 else "object"):
            errors.append(f"Line {n} has an incorrect label")
        if p.source in seen:
            errors.append(f"Line {n} repeats another instruction")
        seen.add(p.source)
        mistakes = issues(p)
        errors.extend(f"Line {n}. {s}" for s in mistakes)
        if 13 <= n <= 24 and not mistakes:
            v = p.source[p.source.index("you", 1) + 1]
            if v in verbs:
                errors.append(f"Line {n} repeats an uncommon verb")
            verbs.add(v)
    if errors:
        raise SystemExit("\n".join(errors))
    print(name, len(lines), "controlled prompts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=AUTHORS)
    verify(parser.parse_args().name)
