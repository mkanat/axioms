"""Verify the source passages, earlier cues, transported intervals and novelty."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer
from ai.training.completion.audit import Record
from ai.training.completion.evaluate import longest
from ai.training.insertion.bases import cues
from ai.training.insertion.report import decisions
from ai.training.insertion.run import METHODS
from ai.training.insertion.study import OUT, shift, trials

if TYPE_CHECKING:
    from ai.training.completion.index import Index
    from ai.training.insertion.bases import Words
    from ai.training.insertion.run import Trace


def at_most_one(a: Words, b: Words) -> bool:
    """Compare two strings from their first mismatch to the remaining suffix."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    mismatch = next(
        (i for i, (u, v) in enumerate(zip(a, b, strict=False)) if u != v),
        len(a),
    )
    return a[mismatch + int(len(a) == len(b)) :] == b[mismatch + 1 :]


def edit(table: Index, words: Words) -> bool:
    """Check both endpoint triples, at least one of which survives any one edit."""
    if len(words) < 6:
        raise ValueError("Need disjoint triples")
    for left in (True, False):
        triple = words[:3] if left else words[-3:]
        for pos in table.witnesses(triple, 3):
            for n in range(len(words) - 1, len(words) + 2):
                start = pos - 2 if left else pos - n + 1
                if start < 2 or start + n > len(table.text):
                    continue
                actual = tuple(table.text[start : start + n])
                if 0 not in actual and at_most_one(actual, words):
                    return True
    return False


def earlier(w: Writer, p: Words, a: Trace, words: Words, method: str) -> None:
    """Check the held positions in two books other than the base source."""
    t = w.table.text
    if not 1 <= a.chosen <= 3:
        raise ValueError("Missing cue position")
    if len({w.book(i) for i in (a.source, a.first, a.second)}) != 3:
        raise ValueError("Repeated support book")
    stops = {0, w.period, w.table.ids["!"], w.table.ids["?"]}
    for site in (a.first, a.second):
        if t[site] != words[a.chosen - 1]:
            raise ValueError("Wrong early association")
        offset = 0 if method == "near" else a.chosen
        if offset and t[site - offset] != p[-1]:
            raise ValueError("Wrong offset")
        for j in range(site - 1, max(-1, site - 25), -1):
            if t[j] in stops:
                raise ValueError("Crossed a stop")
            if j < site - offset and t[j] == a.cue:
                break
        else:
            raise ValueError("No opening witness")


def insertion(w: Writer, a: Trace, words: Words, method: str) -> Words:
    """Remove the addition, recover the donor and inspect a separate use."""
    t = w.table.text
    b = words[: a.start] + words[a.start + a.size :]
    if not a.chosen <= a.start <= len(b) or a.size not in {2, 3}:
        raise ValueError("Changed the protected interval")
    if (method == "period") != (a.start == len(b)):
        raise ValueError("Unexpected gap")
    left = 3 if method == "period" else 2
    right = 4 - left
    if w.book(a.source) == w.book(a.donor):
        raise ValueError("Base and insertion came from one book")
    augmented = (t[a.source], *words, w.period)
    expected = augmented[a.start + 1 - left : a.start + 1 + a.size + right]
    if tuple(t[a.donor - left : a.donor + a.size + right]) != expected:
        raise ValueError("No joint insertion witness")
    if method != "direct":
        if (
            a.support < 2
            or len({w.book(p) for p in (a.source, a.donor, a.filled, a.empty)}) != 4
        ):
            raise ValueError("Insufficient separate evidence")
        example = tuple(t[a.filled - left : a.filled + a.size + right])
        if (
            example == expected
            or example[left : left + a.size] != words[a.start : a.start + a.size]
        ):
            raise ValueError("Incorrect other position")
        if example[:left] + example[-right:] != tuple(t[a.empty : a.empty + 4]):
            raise ValueError("Missing empty interval")
    return b


def check(w: Writer, p: Words, origin: Words, a: Trace, method: str) -> Counter[str]:
    """Test a selected ending against the actual training array."""
    table = w.table
    t = table.text
    parts = a.ending.split()
    if parts[-1] != "." or not all(s.isalpha() for s in parts[:-1]):
        raise ValueError("Unexpected Mass in the ending")
    words = tuple(table.encode(parts[:-1]))
    n = len(words)
    copied = longest(table, list(words))
    one = method == "base" or edit(table, words)
    totals = Counter(
        answered=1,
        words=n,
        longest=copied,
        near=int(one),
        full=int(table.contains((*p, *words, w.period))),
    )
    if method == "early":
        Record(a.source, a.donor, a.start, n, copied).check(table, list(words), list(p))
        return totals
    if a.cue not in cues(table, origin) or t[a.source] != p[-1]:
        raise ValueError("Wrong origin")
    if any(x in p and table.frequency(x) <= 1_500_000 for x in words):
        raise ValueError("Echoed a distinctive word")
    if len(set(words)) != n:
        raise ValueError("Repeated a word")
    earlier(w, p, a, words, method)
    b = words
    if method != "base":
        if one or 4 * copied > 3 * n:
            raise ValueError("Reused an ending")
        b = insertion(w, a, words, method)
        totals[f"added_{a.size}"] += 1
    if not 5 <= len(b) <= 8 or tuple(t[a.source + 1 : a.source + 2 + len(b)]) != (
        *b,
        w.period,
    ):
        raise ValueError("Missing original ending")
    if a.repeated >= 0:
        if w.book(a.source) == w.book(a.repeated) or tuple(
            t[a.repeated : a.repeated + len(b) + 1]
        ) != (*b, w.period):
            raise ValueError("Missing repeated ending")
        totals["repeated"] += 1
    totals["retained"] += len(b)
    totals["chosen_first"] += a.depth == 1
    return totals


def by_origin(w: Writer) -> None:
    """Separate answers according to whether the changed early word won."""
    readers = decisions()
    data = trials()
    labels: dict[bool, Counter[str]] = defaultdict(Counter)
    for i, (p, records) in enumerate(data):
        if "inside" not in records:
            continue
        q, _ = data[i ^ 1]
        cue = w.table.words[records["inside"].cue]
        changed = next(
            x
            for x, y in zip(p.casefold().split(), q.casefold().split(), strict=True)
            if x != y
        )
        group = data[i - i % 2], data[i - i % 2 + 1]
        labels[changed == cue].update(readers.evaluate(group, "inside", i % 2))
    for chosen, counts in sorted(labels.items()):
        print("Changed word won", chosen, dict(sorted(counts.items())))


def audit(w: Writer) -> None:
    """Audit every output and summarize how often the changed word contributed."""
    data = trials()
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    common: Counter[str] = Counter()
    all_text = b""
    for i, (prompt, outputs) in enumerate(data):
        p = tuple(w.table.encode(prompt.split()))
        other = tuple(w.table.encode(data[shift(i, 48)][0].split()))
        paired = data[i ^ 1][0].split()
        (target,) = [
            x
            for x, y in zip(prompt.split(), paired, strict=True)
            if x.casefold() != y.casefold()
        ]
        changed = w.table.ids.get(target.casefold())
        common["literal_opening"] += w.table.contains(p)
        common["changed_selected"] += changed in cues(w.table, p)
        if ("inside" in outputs) != ("base" in outputs and "direct" in outputs):
            raise ValueError("Lost matched control")
        if "inside" in outputs:
            a, b, d = (outputs[m] for m in ("inside", "base", "direct"))
            if (a.source, a.start, a.size) != (
                d.source,
                d.start,
                d.size,
            ) or a.source != b.source:
                raise ValueError("Different source or slot for a matched control")
        for method, trace in outputs.items():
            origin = other if method == "shifted" else p
            totals[method].update(check(w, p, origin, trace, method))
            totals[method]["changed_chosen"] += trace.cue == changed
        all_text += (OUT / "test" / f"{i:02d}.json").read_bytes()
    print("Opening observations", dict(common))
    for name in METHODS:
        print(name, dict(totals[name]))
    print("Trace SHA-256", sha256(all_text).hexdigest())


if __name__ == "__main__":
    writer = Writer.open()
    audit(writer)
    by_origin(writer)
