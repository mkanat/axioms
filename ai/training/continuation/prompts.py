"""Recreate two method-blind prose checks on forty starts apiece."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from ai.training.continuation.matrix import Matrix
from ai.training.continuation.run import WIDTH

HERE = Path(__file__).parent
ROOT = Path("tmp/symbols")
BLIND_SHA256 = "683e61f0a2321e343706966194b14014926dfa194d677690229f9588a3252083"
START_SHA256 = "27edbf4fc3954fd1e671e3a37c25542bee5cf8e5fbc552c095cb0681df52024e"


def generate(matrix: Matrix) -> dict[str, list[str]]:
    """Use the identical first choice and End rule as in the corpus test."""
    groups: dict[str, list[str]] = defaultdict(list)
    for prompt in (HERE / "prompts.txt").read_text(encoding="utf-8").splitlines():
        prefix = tuple(prompt.casefold().split())
        first = matrix.choices(prefix)["repeated"][0]
        d = matrix.distances(prefix, first)["origins"]
        tails = matrix.bounded(prefix, first, d)
        tails.update(matrix.short(prefix))
        for name, suffix in tails.items():
            text = " ".join((*prefix, *suffix))
            groups[name].append(text)
    return groups


def natural(matrix: Matrix) -> dict[str, list[str]]:
    """Hold out unseen visible phrases. Only read answers to supply a control."""
    prompts: dict[str, str] = {}
    with (ROOT / "brown/test.txt").open(encoding="utf-8") as lines:
        for line in lines:
            row = line.casefold().split()
            if len(row) >= WIDTH and all(w.isalpha() for w in row[:WIDTH]):
                prompts.setdefault(" ".join(row[:WIDTH]), " ".join(row))
    groups: dict[str, list[str]] = defaultdict(list)
    for text in sorted(prompts, key=lambda p: sha256(p.encode()).digest()):
        prefix = tuple(text.split())
        if matrix.seen_span(prefix):
            continue
        tails = matrix.start(prefix)
        if not tails:
            continue
        for name, suffix in tails.items():
            groups[name].append(" ".join((*prefix, *suffix)))
        groups["original"].append(prompts[text])
        if len(groups["original"]) == 40:
            break
    return groups


def blind(groups: dict[str, list[str]], label: str, digest: str) -> list[str]:
    """Give identical proposals one anonymous ID, ordered by the text digest."""
    proposals = {text for texts in groups.values() for text in texts}
    rows = sorted(proposals, key=lambda text: sha256(text.encode()).digest())
    target = ROOT / "continuation" / f"{label}blind.tsv"
    target.parent.mkdir(exist_ok=True, parents=True)
    contents = "".join(f"{i}\t{text}\n" for i, text in enumerate(rows, 1))
    if sha256(contents.encode()).hexdigest() != digest:
        raise ValueError("Prompts or completions have changed since the blind reading")
    target.write_text(contents, encoding="utf-8")
    print(target, len(rows))
    return rows


def _content(text: str) -> tuple[str, ...]:
    """Drop trailing punctuation, exposing endings with no lexical addition."""
    tail = text.split()[WIDTH:]
    while tail and not any(char.isalnum() for char in tail[-1]):
        tail.pop()
    return tuple(tail)


def report(
    matrix: Matrix, groups: dict[str, list[str]], label: str, digest: str
) -> None:
    """Match the archived scores to the original anonymous proposals."""
    rows = blind(groups, label, digest)
    scores: dict[str, tuple[int, int]] = {}
    lines = (HERE / f"{label}ratings.tsv").read_text(encoding="utf-8").splitlines()[1:]
    for i, (row, line) in enumerate(zip(rows, lines, strict=True), 1):
        index, a, b = map(int, line.split())
        if index != i or not (0 <= a <= 2 and 0 <= b <= 2):
            raise ValueError(f"Invalid rating for id {i}")
        scores[row] = a, b
    print("Identical ratings", sum(a == b for a, b in scores.values()))
    print(
        "method  novel  both_formed  both_sensible  no_text  sensible_text  sensible_new_text  (reader1,reader2)"
    )
    for name, texts in groups.items():
        novel = [
            text
            for text in texts
            if not matrix.seen_ending(tuple(text.split()[WIDTH:]))
        ]
        counts = Counter(scores[text] for text in texts)
        added = [text for text in texts if _content(text)]
        sensible = [text for text in added if scores[text] == (2, 2)]
        print(
            name,
            len(novel),
            sum(count for (a, b), count in counts.items() if a and b),
            counts[(2, 2)],
            len(texts) - len(added),
            len(sensible),
            sum(not matrix.seen_span(_content(text)) for text in sensible),
            dict(sorted(counts.items())),
        )
    if "brief" in groups:
        print(
            "Changes after aligning by Mobility",
            sum(a != b for a, b in zip(groups["brief"], groups["mobile"], strict=True)),
        )


if __name__ == "__main__":
    with (ROOT / "brown/train.txt").open(encoding="utf-8") as source:
        observations = Matrix(tuple(line.casefold().split()) for line in source)
    report(observations, generate(observations), "", BLIND_SHA256)
    report(observations, natural(observations), "start_", START_SHA256)
