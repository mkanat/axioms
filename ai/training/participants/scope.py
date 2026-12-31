"""Test two hypotheses from the first reading on additional, disjoint examples."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.participants.extract import OUT, ROOT, intervals
from ai.training.participants.panel import KEY, read
from ai.training.participants.positions import learn, observations
from ai.training.participants.rewrite import candidates, example, uid

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions
    from ai.training.participants.rewrite import Example


FOLLOW = OUT / "scope.tsv"
RATINGS = Path(__file__).with_name("scope.tsv")
MODES = ("both", "only_swap")


def bare_counts() -> Counter[bytes]:
    """Count different pairs with unchanged interiors at both orientations."""
    narrow = {t for _, t in observations(OUT / "wiki-train.tsv") if b" " not in t[1]}
    return Counter(m for x, m, y in narrow if x < y and (y, m, x) in narrow)


def common(a: list[bytes], b: list[bytes]) -> int:
    """Measure how far a matched outside edge continues without a change."""
    return next(
        (i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
        min(len(a), len(b)),
    )


def echoes(p: Positions) -> None:
    """After grading, compare margins around ordinary reversals of rare middles."""
    words = {w for w in bare_counts() if w.endswith(p.ending) and not p.wide[w]}
    rows = {i for i, (_, m, _) in observations(OUT / "wiki-train.tsv") if m in words}
    by: dict[tuple[bytes, bytes, bytes], list[tuple[int, list[bytes], list[bytes]]]] = (
        defaultdict(list)
    )
    with (ROOT / "wiki/train.txt").open("rb") as src:
        for i, text in enumerate(src):
            if i in rows:
                for part in intervals(text):
                    if part.inside in words:
                        by[(part.left, part.inside, part.right)].append(
                            (
                                i,
                                text[: part.start].split()[::-1],
                                text[part.stop :].split(),
                            )
                        )
    values: dict[bytes, list[int]] = defaultdict(list)
    for (x, m, y), records in by.items():
        if x >= y or (y, m, x) not in by:
            continue
        widths = (
            max(common(a, c), common(b, d))
            for i, a, b in records
            for j, c, d in by[(y, m, x)]
            if i != j
        )
        values[m].append(max(widths, default=-1))
    for m in sorted(values):
        print("Matching width", m, sorted(values[m], reverse=True))


def compact(p: Positions, s: Example) -> bool:
    """Ask whether a short right margin covers the rest of the sentence."""
    rest = s.right.split()
    return len(rest) == 1 or (len(rest) <= 4 and rest[0] in p.after.same)


def rare(p: Positions, words: set[bytes]) -> Iterator[tuple[Example, str]]:
    """Find more instances of rare middles in the large independent sample."""
    rows = {
        n for n, (_, m, _) in observations(OUT / "structured-train.tsv") if m in words
    }
    root = ROOT / "structured"
    with (
        (root / "train.txt").open("rb") as texts,
        (root / "train.ids").open("rb") as ids,
    ):
        for n, (text, page) in enumerate(zip(texts, ids, strict=True)):
            if n not in rows:
                continue
            for span in intervals(text):
                if span.inside not in words:
                    continue
                s = example(p, n, text, span)
                if s and s.stratum() == "letters":
                    yield s, page.strip().decode()


def pools(
    p: Positions, bare: Counter[bytes]
) -> Iterator[tuple[str, str, Example, str, str]]:
    """Separate direction and margin length, then challenge the letter extension."""
    old = [line.split("\t") for line in KEY.read_text(encoding="utf-8").splitlines()]
    for source in ("structured", "tatoeba"):
        root = ROOT / source
        ids = (root / "test.ids").read_text(encoding="utf-8").splitlines()
        groups = (
            (root / "test.groups").read_text(encoding="utf-8").splitlines()
            if source == "tatoeba"
            else ids
        )
        used = {groups[int(f[6])] for f in old if f[3] == source}
        for s in candidates(p, source, "test"):
            group = groups[s.row]
            if group in used or s.stratum() not in {"letters", "linked", "separate"}:
                continue
            length = "compact" if compact(p, s) else "rest"
            if s.group == "letters":
                if s.wide:
                    continue
                category = "bare" if bare[s.word] and not p.wide[s.word] else "letters"
                if source == "structured" and category != "bare":
                    continue
                category += "." + length
            else:
                if source != "structured":
                    continue
                category = ("shorten." if s.wide else "expand.") + length
            yield source, category, s, ids[s.row], source + group
    words = {w for w in bare if not p.wide[w] and w.endswith(p.ending)}
    for w in sorted(words):
        print("No expansion", w, bare[w], p.narrow[w], flush=True)
    for s, page in rare(p, words):
        yield "extra", s.word.decode(), s, page, "structured" + page


def sampled(
    p: Positions, bare: Counter[bytes]
) -> Iterator[tuple[str, str, Example, str]]:
    """Sample disjoint questions in hash order, up to 24 per group."""
    pools_by_key = sorted(pools(p, bare), key=lambda row: row[2].key())
    available: Counter[tuple[str, str]] = Counter()
    selected: Counter[tuple[str, str]] = Counter()
    used: set[str] = set()
    old = [line.split("\t") for line in KEY.read_text(encoding="utf-8").splitlines()]
    inputs = {f[12].casefold() for f in old}
    for source, category, s, page, group in pools_by_key:
        key = source, category
        available[key] += 1
        question = s.original()
        if selected[key] >= 24 or group in used or question.casefold() in inputs:
            continue
        selected[key] += 1
        used.add(group)
        inputs.add(question.casefold())
        yield source, category, s, page
    for key, value in sorted(available.items()):
        print("Pool", key, value, selected[key])


def prepare() -> None:
    """Make two additional contrasts, with no overlap in readers or source rows."""
    p = learn()
    bare = bare_counts()
    print(
        "Plain reversed middles",
        len(bare),
        sorted(bare.items(), key=lambda e: (-e[1], e[0]))[:8],
    )
    old = [line.split("\t") for line in KEY.read_text(encoding="utf-8").splitlines()]
    displays = {f[0] for f in old}
    ledger = []
    tasks: list[list[str]] = [[] for _ in range(4)]
    i = 0
    for source, category, s, page in sampled(p, bare):
        question = s.original()
        for j, mode in enumerate(MODES):
            full = question + "\t" + s.display(p, mode)
            h = uid(full)
            if h in displays:
                raise ValueError("Duplicate")
            displays.add(h)
            batch = 2 * (i % 2) + (i // 2 + j) % 2
            tasks[batch].append(h + "\t" + full)
            fields = [
                h,
                str(batch),
                mode,
                source,
                category,
                page,
                str(s.row),
                str(s.part.start),
                s.word.decode(),
                str(bare[s.word]),
                str(p.wide[s.word]),
                "compact" if compact(p, s) else "rest",
                full,
            ]
            ledger.append("\t".join(fields))
        i += 1
    FOLLOW.write_text("\n".join(ledger) + "\n", encoding="utf-8")
    for idx, lines in enumerate(tasks):
        (OUT / f"scope{idx}.tsv").write_text(
            "\n".join(sorted(lines)) + "\n", encoding="utf-8"
        )
    print(i, [len(task) for task in tasks], sha256(FOLLOW.read_bytes()).hexdigest())


def labels(fields: list[str]) -> Iterator[tuple[str, str, str]]:
    """Report the same readers by evidence and right edge."""
    _, _, mode, source, group, _, _, _, m, bare, wide, length, _ = fields
    yield source, group, mode
    if source == "structured" and int(wide):
        yield "length", length, mode
        yield "ordinary", "also_bare" if int(bare) else "no_bare", mode
    if source == "extra" or group.startswith("bare."):
        yield "bare", m, mode
        yield "bare_length", length, mode


def score() -> None:
    """Compare two edits made on exactly the same inputs."""
    grades = read(RATINGS)
    seen: set[str] = set()
    tally: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    for line in FOLLOW.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t", 12)
        h, display = fields[0], fields[-1]
        if h in seen or h != uid(display):
            raise ValueError("Unexpected display")
        seen.add(h)
        a, b = grades[h]
        for key in labels(fields):
            c = tally[key]
            c["n"] += 1
            c["natural"] += a in {"1", "2"} and b in {"1", "2"}
            c["kept"] += a == b == "2"
            c["uncertain"] += "?" in {a, b}
    if seen != grades.keys():
        raise ValueError("Unused grades")
    print("Agreement", sum(a == b for a, b in grades.values()), "of", len(grades))
    for k, c in sorted(tally.items()):
        print(*k, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--echoes", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        prepare()
    elif args.echoes:
        echoes(learn())
    else:
        score()
