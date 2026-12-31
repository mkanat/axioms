"""Check the component counts behind the name examples and changing positions."""

from __future__ import annotations

from collections import Counter

from ai.training.initials.realign.assess import Summary, reverse, titles, trials
from ai.training.initials.realign.learn import inputs
from ai.training.initials.realign.panel import reviewed
from ai.training.initials.realign.paths import Uses, markers


def explain() -> None:
    """Identify repeated forms among the discrepancies between title and reader checks."""
    rows = trials("test")
    words = markers()["0123"]
    labels = titles("test", rows, Summary())
    checked = reverse("test")
    methods = list(next(iter(rows.values())).answers)
    print("reverse", len(checked))
    for m in methods:
        print(m, sum(rows[k].answers[m][0] == v for k, v in checked.items()))
    miss: Counter[str] = Counter()
    common: Counter[str] = Counter()
    starts: Counter[str] = Counter()
    for key, label in labels.items():
        row = rows[key]
        if row.answers["of"][0] == label and row.answers["single"][0] != label:
            word = row.e.prior[int(label) - 10]
            miss[word] += 1
            common[row.names[label]] += 1
            starts["marked" if word in words else "unmarked"] += 1
    print(
        "title losses to of", starts.most_common(), "initial words", miss.most_common(5)
    )
    print("different names", len(common), "most repetitions", max(common.values()))
    uses = Uses()
    for item in inputs():
        if len(item.options) == 1:
            uses.add(item.prior, item.options[0])
    print("word retained omitted mark")
    for term in ("Order", "of", "Office", "and", "Aeronautics"):
        print(term, uses.taken[term], uses.omitted[term], term in words)


def audit() -> None:
    """Preserve both fields on disagreements between an agreed name and first letter."""
    rows = trials("test")
    offsets: Counter[int] = Counter()
    print("page row column short agreed_start agreed_letters previous later")
    for key, (a, b) in reviewed().items():
        if a == b and a.start.isdigit() and a.letters.isdigit():
            offsets[int(a.start) - int(a.letters[0])] += 1
        t = rows[key]
        if a.letters != b.letters or not a.letters.isdigit():
            continue
        p, q = t.answers["previous"], t.answers["later"]
        if p != q or t.e.answer() in {"ANZAC", "GPL", "OAR", "NASA"}:
            print(
                t.where.page,
                *key,
                t.e.answer(),
                a.start if a.start == b.start else "?",
                a.letters,
                p,
                q,
            )
    print("agreed name minus initial", sorted(offsets.items()))


if __name__ == "__main__":
    explain()
    audit()
