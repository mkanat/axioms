"""Check novelty, contributor concentration and the two competing edits."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.participants.extract import ROOT, intervals
from ai.training.participants.panel import KEY, RATINGS, read
from ai.training.participants.positions import learn
from ai.training.participants.rewrite import KINDS, example, uid

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions
    from ai.training.participants.rewrite import Example


class Reading(NamedTuple):
    """Grades, visible input and the two distinct applications of the operation."""

    proposal: Example
    altered: str
    kept: bool
    both_distinct: bool
    article: str
    owner: str
    role: str


def checks(source: str, p: Positions) -> Iterator[Reading]:
    """Restore displays from the original corpus at their exact byte positions."""
    labels = read(RATINGS)
    rows = (ROOT / source / "test.txt").read_bytes().splitlines()
    for line in KEY.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if fields[3] != source or fields[2] != "both":
            continue
        i = int(fields[6])
        text = rows[i]
        span = next(x for x in intervals(text) if x.start == int(fields[7]))
        obs = example(p, i, text, span)
        if (
            not obs
            or obs.original() != fields[12]
            or obs.display(p, "both") != fields[13]
        ):
            raise ValueError("Changed example")
        scores = [labels[uid(obs.original() + "\t" + obs.display(p, m))] for m in KINDS]
        kept = scores[0] == ("2", "2")
        yield Reading(
            obs,
            fields[13],
            kept,
            kept and all(x == ("1", "1") for x in scores[1:]),
            fields[4],
            fields[5],
            fields[8],
        )


def seen(index: Index, words: bytes) -> bool:
    """Search all case-folded occurrences, even inside longer capitalized runs."""
    return index.contains(index.encode(words.decode().split()))


def report(source: str, p: Positions, wiki: Index) -> None:
    """Separate direct evidence, observed positions and letter-only transfer."""
    index = Index(ROOT / source / "index")
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    pairs: dict[tuple[bytes, bytes], list[int]] = defaultdict(list)
    words: dict[bytes, list[int]] = defaultdict(list)
    for reading in checks(source, p):
        item, keep = reading.proposal, reading.kept
        part = item.part
        inside = item.word if item.wide else p.order.long(item.word)
        proposed = b" ".join([part.right, inside, part.left])
        if reading.role not in {"linked", "separate", "letters"}:
            continue
        # Group both directions of a recurring name pair together.
        pairs[min((part.left, part.right), (part.right, part.left))].append(int(keep))
        words[item.word].append(int(keep))
        known = seen(wiki, part.show()) or seen(wiki, proposed)
        duplicate = seen(index, proposed)
        first = part.left.split()[0]
        last = part.right.split()[-1]
        flags = {
            "all": True,
            "source_and_edit_absent_Wiki": not known,
            "edit_absent_target_train": not duplicate,
            "no_initial": not (len(first) == 1 or len(last) == 1),
            "no_Tom_or_Mary": not ({part.left, part.right} & {b"Tom", b"Mary"}),
            "no_CK_or_Tom_or_Mary": reading.owner != "CK"
            and not ({part.left, part.right} & {b"Tom", b"Mary"}),
            "disputed_mass": item.word == b"married",
            "both_positions": reading.role != "letters",
            "strict": reading.role != "letters"
            and len(first) > 1
            and len(last) > 1
            and not known
            and not duplicate,
        }
        for name, ok in flags.items():
            if ok:
                c = totals[name]
                c["total"] += 1
                c["kept"] += keep
                c["both_rejected_naturally"] += reading.both_distinct
    for key, count in totals.items():
        print(source, key, dict(count))
    for label, grouped in [
        ("unordered pair", pairs.values()),
        ("middle", words.values()),
    ]:
        print(
            source,
            label,
            len(grouped),
            sum(sum(v) / len(v) for v in grouped) / len(grouped),
            "largest",
            max(map(len, grouped)),
        )


def exterior(text: bytes) -> str:
    """Remove punctuation and case from the tokens of a sentence margin."""
    return " ".join(
        filter(
            None,
            (
                "".join(c for c in w if c.isalnum())
                for w in text.decode().casefold().split()
            ),
        )
    )


def templates(source: str, p: Positions) -> None:
    """Give every distinct pair of surrounding strings the same weight."""
    by: dict[tuple[str, str], list[int]] = defaultdict(list)
    for reading in checks(source, p):
        item = reading.proposal
        if reading.role in {"linked", "separate"} or (
            source == "tatoeba" and reading.role == "letters"
        ):
            by[(exterior(item.left), exterior(item.right))].append(int(reading.kept))
    print(
        source,
        "unique surrounding forms",
        len(by),
        "largest",
        max(map(len, by.values())),
        "equal weight",
        sum(sum(v) / len(v) for v in by.values()) / len(by),
        "with outside words",
        sum(sum(v) for k, v in by.items() if any(k)),
        sum(len(v) for k, v in by.items() if any(k)),
    )


def links(p: Positions, split: str) -> None:
    """Count independent reference labels for potential short-to-long changes."""
    root = ROOT / "tatoeba"
    by: dict[tuple[bytes, bytes, bytes], set[int]] = defaultdict(set)
    with (
        (root / f"{split}.ids").open("rb") as ids,
        (root / f"{split}.txt").open("rb") as texts,
    ):
        for i, text in zip(ids, texts, strict=True):
            for part in intervals(text):
                if p.origin(part.inside):
                    by[(part.left, part.inside, part.right)].add(int(i))
    pairs: set[tuple[int, int]] = set()
    for (x, word, y), rows in by.items():
        if b" " not in word:
            continue
        target = p.origin(word)
        if not target or p.group(target[1]) == "other":
            continue
        for first in rows:
            for second in by.get((y, target[1], x), set()):
                if first != second:
                    pairs.add((min(first, second), max(first, second)))
    with (root / f"{split}.links").open("rb") as source:
        labels = {(int(a), int(b)) for line in source for a, b, _, _ in [line.split()]}
    print(
        "Tatoeba",
        split,
        "labels",
        len(labels),
        "pairs",
        len(pairs),
        "linked",
        len(pairs & labels),
    )


if __name__ == "__main__":
    model = learn()
    discovery = Index(ROOT / "wiki" / "index")
    for corpus in ("tatoeba", "structured"):
        report(corpus, model, discovery)
        templates(corpus, model)
    for stage in ("dev", "test"):
        links(model, stage)
