"""Check whether different visible context changes a genuinely ambiguous name."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.report import read_results

if TYPE_CHECKING:
    from ai.training.name_endings.report import Case

RATINGS = Path(__file__).with_name("matched.tsv")
PAIRS = 80


class Prompt(NamedTuple):
    """A title match whose ending is concealed from the reader."""

    page: str
    at: int
    tail: tuple[str, ...]


def paired() -> list[tuple[str, Prompt, Prompt]]:
    """Use the same two final Masses and never reuse a page or a head."""
    choices: dict[tuple[str, ...], list[Prompt]] = defaultdict(list)
    prior = {
        s.split("\t")[1]
        for s in (OUT / "source.tsv").read_text(encoding="utf-8").splitlines()
    }
    with (
        (OUT / "test.keys").open(encoding="utf-8") as key,
        (OUT / "test.txt").open(encoding="utf-8") as visible,
    ):
        for line, prefix in zip(key, visible, strict=True):
            uid, at, kind, full, _ = line.rstrip().split("\t")
            if kind == "mention" and uid not in prior:
                last = tuple(prefix.casefold().split()[-2:])
                choices[last].append(
                    Prompt(uid, int(at), tuple(full.casefold().split()[1:]))
                )
    used: set[str] = set()
    pairs: list[tuple[str, Prompt, Prompt]] = []
    for kind in ("stop", "different"):
        count = 0
        for ending in sorted(choices, key=lambda x: number(f"{kind}/{' '.join(x)}")):
            if ending[-1] in used:
                continue
            ordered = sorted(choices[ending], key=lambda x: number(f"pair/{x.page}"))
            a = next(
                (p for p in ordered if bool(p.tail) == (kind == "different")), None
            )
            if not a:
                continue
            b = next((p for p in ordered if p.tail and p.tail != a.tail), None)
            if not b:
                continue
            pairs.append((kind, a, b))
            used.add(ending[-1])
            count += 1
            if count >= PAIRS:
                break
        if count != PAIRS:
            raise ValueError("Not enough matched cases")
    return pairs


def displays() -> dict[str, tuple[str, str]]:
    """Show only the surrounding prose, mixing cases across both panels."""
    focus = {q.page: q.at for _, a, b in paired() for q in (a, b)}
    records = {}
    with (
        (SOURCE / "test.ids").open(encoding="utf-8") as pages,
        (SOURCE / "test.txt").open(encoding="utf-8") as articles,
    ):
        for raw, line in zip(pages, articles, strict=True):
            uid = raw.strip()
            if uid in focus:
                i = focus[uid]
                words = line.split()
                view = "\t".join(
                    (
                        " ".join(words[max(i - 12, 0) : i]),
                        words[i],
                        " ".join(words[i + 1 : i + 13]),
                    )
                )
                records[sha256(view.encode()).hexdigest()[:12]] = (uid, view)
    if len(records) != 4 * PAIRS:
        raise ValueError("Missing or repeated displays")
    return records


def compare(cases: list[tuple[Case, Case]], mode: str) -> Counter[str]:
    """Count exact pairs, crossed matches and equal proposals."""
    stats: Counter[str] = Counter()
    for x, y in cases:
        a, b = x.choices[mode], y.choices[mode]
        first, second = a == x.tail, b == y.tail
        stats["correct"] += first + second
        stats["crossed"] += (a == y.tail) + (b == x.tail)
        stats["both"] += first and second
        stats["flipped"] += a == y.tail and b == x.tail
        stats["same"] += a == b
        stats["lengths"] += bool(a) == bool(x.tail) and bool(b) == bool(y.tail)
    return stats


def report(limit: int) -> None:
    """Compare all matched labels and those endorsed by both fresh readers."""
    pages = displays()
    answers = {}
    for line in RATINGS.read_text(encoding="utf-8").splitlines():
        uid, first, second = line.split("\t")
        page, _ = pages[uid]
        if page in answers or not 0 <= int(first) <= 7 or not 0 <= int(second) <= 7:
            raise ValueError("Bad rating")
        answers[page] = int(first), int(second)
    if len(pages) != len(answers):
        raise ValueError("Missing ratings")
    print("Readers agreed", sum(a == b for a, b in answers.values()), len(answers))
    data = {r.page: r for r in read_results(OUT, "test", limit) if r.kind == "mention"}
    groups: dict[tuple[str, str], list[tuple[Case, Case]]] = defaultdict(list)
    for label, a, b in paired():
        x, y = data[a.page], data[b.page]
        groups[(label, "all")].append((x, y))
        if all(answers[q.page] == (len(q.tail) + 1,) * 2 for q in (a, b)):
            groups[(label, "accepted")].append((x, y))
    for panel, items in groups.items():
        print(*panel, len(items))
        for mode in (
            "modal",
            "consecutive",
            "signed",
            "nearby",
            "joint",
            "licensed",
            "single",
            "column",
            "binary",
        ):
            print(mode, dict(compare(items, mode)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    if args.prepare:
        rows = sorted(displays().items())
        for i in range(2):
            (OUT / f"matched{i}.tsv").write_text(
                "".join(f"{k}\t{v}\n" for k, (_, v) in rows[i::2]), encoding="utf-8"
            )
    else:
        report(args.limit)
