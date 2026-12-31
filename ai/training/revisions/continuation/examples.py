"""Reopen a stored answer, prompt and training witnesses by page ID and cut."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.novel import (
    DRAFT,
    SCREEN,
    draft_text,
    letters,
    template,
)
from ai.training.revisions.continuation.prepare import ROOT
from ai.training.revisions.continuation.tables import (
    MISSING,
    Names,
    Text,
    Written,
    numbers,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Words

RULES = ("base", "older", "same_width", "bridge", "raw", "donor", "late", "marked")
DRAFTS = {
    1: "base6",
    3: "marked6",
    6: "marked1",
    12: "wrong_old6",
    13: "once6",
    14: "origin6",
    15: "donor6",
}


def citation(address: str) -> None:
    """Provide Wikipedia attribution for both sides of one article."""
    pid, rev, old, new = address.split()
    print("Wikipedia contributors, CC BY-SA 4.0, tokenized and case-folded")
    print(f"  earlier row {old}  https://en.wikipedia.org/?curid={pid}")
    print(f"  current row {new}  https://en.wikipedia.org/w/index.php?oldid={rev}")


def locations(folder: Path, ledger: Written) -> dict[str, int]:
    """Find the first examples in fixed classes. These are selected by outcome."""
    out = folder / "written"
    alpha = (out / "alphabetic").read_bytes()
    new = letters(folder)
    choices: dict[str, int] = {}
    for n, _, _, _, shared in SCREEN.iter_unpack(mapped(out / "issued6")):
        if shared == MISSING:
            continue
        row, cut = ledger.locate(n)
        truth = ledger.current.row(row)[cut : cut + 6]
        if len(truth) < 6:
            continue
        data, answers = ledger.full(n)
        x, y = template(ledger, n)
        clean = all(alpha[w] for w in x + y)
        if truth == answers["base"] and truth != answers["marked"] and clean:
            choices.setdefault("damage", n)
        if truth != answers["marked"] or truth in {answers["base"], answers["donor"]}:
            continue
        if not x and clean:
            choices.setdefault("insert", n)
        if x and clean and len(x) != len(y):
            choices.setdefault("unequal", n)
        if data.before and (n, 6, 1) in new:
            choices.setdefault("letters", n)
            if not shared:
                choices.setdefault("new_interval", n)
            if clean:
                choices.setdefault("alpha_interval", n)
    return choices


def show_prompt(names: Names, ledger: Written, n: int) -> None:
    """Display the visible information separately from the author's continuation."""
    row, cut = ledger.locate(n)
    old = ledger.old.row(row)
    now = ledger.current.row(row)
    r, replies = ledger.full(n)
    print(f"  visible count {cut}  gap {r.gap}  old origin {r.anchor}")
    print("  old  ", names.show(old[: r.anchor]), "|", names.show(old[r.anchor :]))
    print("  given", names.show(now[:cut]))
    if r.flags & 1:
        print(
            f"  donor count {r.n1}  whole support {r.support}  left {r.l1}  right {r.r1}"
        )
        if r.before < 6:
            x, y = template(ledger, n)
            print(
                f"  proposal [{names.show(x)}] to [{names.show(y)}], then old offset {r.anchor + r.resume}"
            )
    for method in RULES:
        answer = replies[method]
        print(f"  {method:<11}", format_reply(names, answer))
    print("  author     ", names.show(now[cut : cut + 6]))


def format_reply(names: Names, words: Words) -> str:
    """Distinguish End from abstention."""
    if words[0] == MISSING:
        return "[abstain]"
    return names.show(words) + (" [End]" if not words[5] else "")


def show_witnesses(folder: Path, names: Names, ledger: Written, n: int) -> None:
    """Print the exact training offsets and the texts around them."""
    path = folder.parent / "train"
    training = Text(path / "current")
    past = Text(path / "old")
    anchors = numbers(path / "next")
    r = ledger.record(n)
    sites = {"current": r.current}
    if r.flags & 1:
        sites.update(raw=r.raw_site, marked=r.site)
    needed = {bisect_right(training.starts, p) - 1 for p in sites.values() if p}
    labels = {}
    with (path / "labels").open(encoding="ascii") as f:
        for row, s in enumerate(f):
            if row in needed:
                labels[row] = s
                if len(labels) == len(needed):
                    break
    for p in sorted(set(sites.values()) - {0}):
        row = bisect_right(training.starts, p) - 1
        print(
            "Training witness for",
            " and ".join(name for name, site in sites.items() if site == p),
        )
        citation(labels[row])
        for label, source, at in (
            ("older  ", past, anchors[p]),
            ("current", training, p + 1),
        ):
            text = source.row(row)
            a = at - source.starts[row]
            print(
                f"  {label} {a}",
                names.show(text[max(0, a - 10) : a]),
                "|",
                names.show(text[a : a + 12]),
            )


def show_draft(folder: Path, names: Names, ledger: Written, n: int) -> None:
    """Show self-written replies if this occasion initiated a draft."""
    for packet in DRAFT.iter_unpack(mapped(folder / "written" / "drafts")):
        if packet[0] != n:
            continue
        row, cut = ledger.locate(n)
        print("Longer continuations from this cut")
        for index, label in DRAFTS.items():
            print(f"  {label:<12}", names.show(draft_text(packet, index)))
        print("  author      ", names.show(ledger.current.row(row)[cut : cut + 36]))
        return


def examples(folder: Path, page: int, cut: int, *, search: bool) -> None:
    """Read only from saved outputs. A new search never changes any proposal."""
    ledger = Written(folder)
    metadata = (folder / "labels").read_text(encoding="ascii").splitlines()
    if search:
        for name, n in locations(folder, ledger).items():
            row, at = ledger.locate(n)
            print(name, "--page", metadata[row].split()[0], "--cut", at)
        return
    rows = {int(s.split()[0]): i for i, s in enumerate(metadata)}
    if page not in rows:
        raise ValueError("Page absent from this split")
    row = rows[page]
    if not 1 <= cut <= len(ledger.current.row(row)):
        raise ValueError("Cut outside page")
    n = ledger.offsets[row] + cut - 1
    names = Names(folder)
    citation(metadata[row])
    show_prompt(names, ledger, n)
    show_draft(folder, names, ledger, n)
    show_witnesses(folder, names, ledger, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="dev", choices=("dev", "test", "pilot"))
    parser.add_argument("--page", type=int, default=0)
    parser.add_argument("--cut", type=int, default=0)
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    if not args.list and not (args.page and args.cut):
        parser.error("Use --list or supply --page and --cut")
    examples(
        ROOT / ("pilot/dev" if args.split == "pilot" else args.split),
        args.page,
        args.cut,
        search=args.list,
    )
