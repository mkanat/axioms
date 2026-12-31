"""Trace the Masses of each continuation back to PG-19, independently of search."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer
from ai.training.completion.audit import near
from ai.training.completion.evaluate import key, longest
from ai.training.interiors.display import full, trials
from ai.training.interiors.run import OUT
from ai.training.interiors.study import METHODS, Output, shifted

if TYPE_CHECKING:
    from ai.training.completion.index import Index


def single_gap(a: list[int], b: list[int]) -> bool:
    """Check whether removing one word from the longer interval leaves the other."""
    if len(b) < len(a):
        a, b = b, a
    if len(b) != len(a) + 1:
        return False
    for j, x in enumerate(a):
        if b[j] != x:
            return a[j:] == b[j + 1 :]
    return True


def one_gap_away(t: Index, words: list[int]) -> bool:
    """Check both endpoint triples for a single insertion or deletion anywhere."""
    if len(words) < 6:
        raise ValueError("Need two disjoint triples")
    for left in (True, False):
        triple = words[:3] if left else words[-3:]
        for pos in t.witnesses(triple, 3):
            for n in (len(words) - 1, len(words) + 1):
                start = pos - 2 if left else pos - n + 1
                if start < 0:
                    continue
                actual = list(t.text[start : start + n])
                if len(actual) == n and 0 not in actual and single_gap(actual, words):
                    return True
    return False


def origins(w: Writer, p: list[int]) -> set[int]:
    """Recompute the eligible origins directly from the prompt."""
    t = w.table
    mass = {x for x in p if 64 <= t.frequency(x) <= 1500000 and t.words[x].isalpha()}
    return set(sorted(mass, key=lambda x: (t.frequency(x), x))[:3])


def verify(
    w: Writer, entry: Output, p: list[int], cue_words: set[int], method: str
) -> Counter[str]:
    """Count copies and check every position in the two source passages."""
    t = w.table
    parts = entry.body.split()
    n = len(parts) - 1
    words = t.encode(parts[:-1])
    if parts[-1] != "." or not 7 <= n <= 11 or min(words) < 1 or len(set(words)) != n:
        raise ValueError("Bad ending")
    pos = entry.first
    donor = list(t.text[pos + 1 : pos + 1 + n])
    if (
        t.text[pos] != p[-1]
        or t.text[pos + 1 + n] != w.period
        or len(set(donor)) != n
        or donor[0] == p[-1]
        or not all(t.words[x].isalpha() for x in words + donor)
    ):
        raise ValueError("Wrong start, end or source")
    result: Counter[str] = Counter()
    result["answers"] += 1
    result["words"] += n
    result["max_copy_total"] += longest(t, words)
    result["one_change_or_less"] += near(t, words)
    result["starts_matching_3"] += list(t.text[pos - 2 : pos + 1]) == p[-3:]
    result["starts_matching_2"] += list(t.text[pos - 1 : pos + 1]) == p[-2:]
    if method in {"source", "row"}:
        if words != donor or entry != Output(entry.body, pos):
            raise ValueError("Changed direct comparison")
        return result
    result["one_gap"] += one_gap_away(t, words)
    j, k, z, cue = entry.start, entry.length, entry.swap, entry.cue
    if not (2 <= k <= 4 and j >= 2 and j + k <= n - 2):
        raise ValueError("Bad interval")
    if not (w.book(pos) != w.book(z) and t.row(z - 1) == t.row(cue) == t.row(z + k)):
        raise ValueError("Wrong sources")
    if t.text[cue] not in cue_words or not cue - 24 <= z - 1 < z + k <= cue + 24:
        raise ValueError("Unrelated cue")
    change = words[j : j + k]
    if not (
        set(change).isdisjoint(set(p).union(donor))
        and cue_words.isdisjoint(donor + words)
    ):
        raise ValueError("Repetition")
    if not (
        list(t.text[z - 1 : z + k + 1]) == [donor[j - 1], *change, donor[j + k]]
        and words == [*donor[:j], *change, *donor[j + k :]]
    ):
        raise ValueError("Bad interpolation")
    if 4 * result["max_copy_total"] > 3 * n:
        raise ValueError("Too long a copy")
    all_four = all(t.contains(words[i : i + 4]) for i in range(n - 3))
    if method != "unrestricted" and not all_four:
        raise ValueError("Missing Collection")
    result["supported"] += all_four
    result[f"length_{k}"] += 1
    return result


def audit(w: Writer) -> None:
    """Check every record, including the displaced evidence and unedited source."""
    panel = trials()
    prompts = [w.table.encode(p.split()) for p, _ in panel]
    selected = [origins(w, x) for x in prompts]
    totals: Counter[str] = Counter()
    for i, (entry, rows) in enumerate(panel):
        if set(rows).difference(METHODS) or (("both" in rows) != ("source" in rows)):
            raise ValueError("Wrong method set")
        if "both" in rows and rows["source"].first != rows["both"].first:
            raise ValueError("Wrong original")
        (x,) = set(prompts[i]).difference(prompts[i ^ 1])
        totals["changed_selected"] += x in selected[i]
        totals["prompt_in_train"] += w.table.contains(prompts[i])
        if "both" in rows:
            totals["changed_contributed_observation"] += (
                w.table.text[rows["both"].cue] == x
            )
        if any(
            w.table.contains(w.table.encode(full(entry, r).split()))
            for r in rows.values()
        ):
            totals["full_in_train"] += 1
    print("prompts", dict(totals), flush=True)
    for method in METHODS:
        summary: Counter[str] = Counter()
        for i, (_, rows) in enumerate(panel):
            if method in rows:
                other = shifted(i) if method == "displaced" else i
                summary.update(
                    verify(w, rows[method], prompts[i], selected[other], method)
                )
        print(method, dict(summary), flush=True)
    data = b"".join(
        (OUT / f"trial-{i:02d}.json").read_bytes() for i in range(len(panel))
    )
    print("trials", sha256(data).hexdigest())
    print("ordered prompts", key("\n".join(t for t, _ in panel)))


if __name__ == "__main__":
    audit(Writer.open())
