"""Transfer an observed change of Mass between aligned two-word Collections."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import permutations
from typing import TYPE_CHECKING

from ai.training.substitution.expand import other_rows
from ai.training.substitution.run import OUTPUT, paragraphs

if TYPE_CHECKING:
    from collections.abc import Iterator

type Mapping = dict[str, tuple[str, str]]


def proposals(mapping: Mapping, prefix: int = 4) -> dict[tuple[str, str], int]:
    """Predict each row without using its own proposed replacement."""
    result: dict[tuple[str, str], int] = {}
    for slot in (0, 1):
        groups: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)
        origins: dict[str, list[str]] = defaultdict(list)
        for word, pair in mapping.items():
            variable, anchor = pair[slot], pair[1 - slot]
            groups[(word[:prefix], anchor)][word] = variable
            origins[variable].append(word)
        for (stem, anchor), family in groups.items():
            for (a, u), (b, v) in permutations(family.items(), 2):
                if u == v:
                    continue
                start = prefix
                while start < min(len(a), len(b)) and a[start] == b[start]:
                    start += 1
                old, new = a[start:], b[start:]
                for c in origins[u]:
                    other = mapping[c][1 - slot]
                    if c[:prefix] == stem or other == anchor or not c.endswith(old):
                        continue
                    d = c.removesuffix(old) + new
                    if d not in mapping or d[:prefix] != c[:prefix]:
                        continue
                    # Neither the held-out row nor its proposed occupant votes for itself.
                    partners = groups[(c[:prefix], other)]
                    known = {
                        form
                        for name, form in partners.items()
                        if name != d and form != v
                    }
                    support = len(known.intersection(family.values()))
                    phrase = f"{v} {other}" if slot == 0 else f"{other} {v}"
                    key = d, phrase
                    result[key] = max(result.get(key, 0), support)
    return result


type Frames = dict[str, set[tuple[str, str]]]


def observe(
    rows: Iterator[list[str]], words: set[str], phrases: set[str]
) -> tuple[Frames, Counter[str]]:
    """Recheck the specific proposed forms without the frequency cutoff."""
    pairs = {tuple(y.split()): y for y in phrases}
    frames: Frames = defaultdict(set)
    counts: Counter[str] = Counter()
    for row in rows:
        for i, w in enumerate(row):
            if w in words:
                counts[w] += 1
                if i and i + 1 < len(row):
                    frames[w].add((row[i - 1], row[i + 1]))
            if i + 1 < len(row) and (y := pairs.get((w, row[i + 1]))):
                counts[y] += 1
                if i and i + 2 < len(row):
                    frames[y].add((row[i - 1], row[i + 2]))
    return frames, counts


def _show(
    word: str, form: str, wiki: Frames, other: Frames, counts: Counter[str]
) -> None:
    shared = len(wiki[word] & wiki[form])
    total = len(wiki[word] | wiki[form])
    print(
        form,
        counts[form],
        "occurrences",
        len(wiki[form]),
        "positions",
        f"{shared}/{total}",
        sorted(other[word] & wiki[form]),
    )


def alternatives(
    rows: Iterator[list[str]], word: str, positions: set[tuple[str, str]]
) -> set[str]:
    """Find every Collection attested in two distinct positions of this word."""
    origins = {left for left, _ in positions}
    seen: Frames = defaultdict(set)
    for row in rows:
        for i, left in enumerate(row):
            if left not in origins or i + 3 >= len(row):
                continue
            frame = left, row[i + 3]
            if frame in positions:
                pair = row[i + 1 : i + 3]
                if word not in pair and all(w.isalpha() and w.islower() for w in pair):
                    seen[" ".join(pair)].add(frame)
    return {y for y, frames in seen.items() if len(frames) >= 2}


def unrestricted(word: str, proposal: str, other: Frames) -> None:
    """Compare the strongest analogy to every candidate without the cutoff."""
    choices = alternatives(paragraphs(), word, other[word])
    wiki, counts = observe(paragraphs(), {word}, choices | {proposal})
    scores = {
        y: len(wiki[word] & wiki[y]) / len(wiki[word] | wiki[y])
        for y in choices | {proposal}
    }
    print(
        len(choices),
        "eligible Collections,",
        sum(scores[y] > scores[proposal] for y in choices),
        "ahead,",
        sum(scores[y] == scores[proposal] for y in choices),
        "at the same score including the proposal",
    )
    for y in sorted(choices, key=lambda y: (-scores[y], y))[:5]:
        _show(word, y, wiki, other, counts)


def feedback(
    mapping: Mapping,
    previous: dict[tuple[str, str], int],
    accepted: set[tuple[str, str]],
) -> None:
    """Reinsert the verified changes and look for genuinely new proposals."""
    revised = mapping.copy()
    for word, phrase in accepted:
        if revised[word] != mapping[word]:
            raise ValueError(f"Competing repairs for {word}")
        first, second = phrase.split()
        revised[word] = first, second
    repeated = proposals(revised)
    new = sorted(repeated.keys() - previous.keys())
    old_phrases = {" ".join(pair) for pair in mapping.values()}
    strong = sorted(pair for pair, k in repeated.items() if k >= 3)
    print(
        len(repeated),
        "proposals after feedback,",
        len(strong),
        "with three or more forms",
        strong,
    )
    print(
        "new",
        new,
        "using previously unselected Collections",
        [pair for pair in new if pair[1] not in old_phrases],
    )


def check(
    guesses: dict[tuple[str, str], int], mapping: Mapping, original: dict[str, str]
) -> None:
    """Check every analogy against its incumbent, retaining the cross-corpus test."""
    words = {w for w, _ in guesses}
    phrases = {y for _, y in guesses} | {" ".join(mapping[w]) for w in words}
    other, _ = observe(other_rows("train"), words, set())
    wiki, counts = observe(paragraphs(), words, phrases)
    report = [
        "forms\tword\tproposal\tincumbent\tpositions\tcount\toverlap\tincumbent overlap\n"
    ]
    maximum = max(guesses.values())
    improved: dict[tuple[str, str], int] = {}
    rare = Counter()
    for (w, y), k in sorted(guesses.items(), key=lambda g: -g[1]):
        old = " ".join(mapping[w])
        support = len(other[w] & wiki[y])
        union = len(wiki[w] | wiki[y])
        score = len(wiki[w] & wiki[y]) / union if union else 0.0
        prior = len(wiki[w] & wiki[old]) / len(wiki[w] | wiki[old])
        if f"{prior:.6f}" != original[w]:
            raise ValueError(f"Original frame count did not reproduce for {w}")
        if support >= 2 and counts[y] < 200:
            rare[k] += 1
        if support >= 2 and w not in y.split() and score > prior:
            if counts[y] >= 200:
                raise ValueError(f"{y} should have been considered directly")
            improved[(w, y)] = k
        report.append(
            f"{k}\t{w}\t{y}\t{old}\t{support}\t{counts[y]}\t{score:.6f}\t{prior:.6f}\n"
        )
        if k == maximum:
            print(w, counts[w], "occurrences", len(wiki[w]), "positions")
            _show(w, y, wiki, other, counts)
            _show(w, old, wiki, other, counts)
            unrestricted(w, y, other)
    print(len(words), "distinct targets")
    print("shared forms, rare proposals in two positions, improvements")
    for n in range(1, maximum + 1):
        print(
            n,
            sum(rare[k] for k in rare if k >= n),
            sum(k >= n for k in improved.values()),
        )
    (OUTPUT / "analogies.tsv").write_text("".join(report), encoding="utf-8")
    feedback(mapping, guesses, set(improved))


def main() -> None:
    """Read the proposed alignments and test the consistency of analogies."""
    lines = (OUTPUT / "proposals.tsv").read_text(encoding="utf-8").splitlines()
    mapping: Mapping = {}
    original: dict[str, str] = {}
    for line in lines[1:]:
        word, phrase, _, _, score, *_ = line.split("\t")
        original[word] = score
        one, two = phrase.split()
        mapping[word] = one, two
    for length in (2, 3, 4):
        guesses = proposals(mapping, length)
        print("initial letters", length)
        for n in range(1, max(guesses.values()) + 1):
            eligible = [
                (word, phrase) for (word, phrase), k in guesses.items() if k >= n
            ]
            print(
                n,
                len(eligible),
                sum(phrase == " ".join(mapping[word]) for word, phrase in eligible),
            )
        if length == 4:
            check(guesses, mapping, original)


if __name__ == "__main__":
    main()
