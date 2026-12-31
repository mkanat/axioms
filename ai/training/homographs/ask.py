"""Trace a choice of meaning and the following word in a supplied prompt."""

from __future__ import annotations

import argparse

from ai.training.completion.index import Index
from ai.training.homographs.evidence import Deck, frame, visible
from ai.training.homographs.panel import ROOT, names
from ai.training.homographs.shift import alternatives, preceding
from ai.training.homographs.study import Evidence, peer_names


def ask(deck: Deck, prompt: str) -> None:
    """Read a space-separated prompt with one blank after the ambiguous Mass."""
    words = prompt.casefold().split()
    if words.count("___") != 1 or words[0] == "___":
        raise ValueError("Use one ___ immediately after a name in names.tsv")
    gap = words.index("___")
    pair = next((p for p in names() if p.mass.casefold() == words[gap - 1]), None)
    if pair is None:
        raise ValueError(f"Choose the word before ___ from {[p.mass for p in names()]}")
    e = Evidence(deck, pair)
    index = deck.index
    context = frame(index.encode(words[: gap - 1]), index.encode(words[gap:]))
    scores = e.align(context)
    print(prompt)
    for label, title, card, peers in zip(
        "AB", pair.titles(), (e.a, e.b), (e.peers_a, e.peers_b), strict=True
    ):
        print(label, title, "row", card.row)
        print("  Origins", *sorted(index.words[w] for w in card.origins))
        print("  Other titles", peer_names(index, peers))
    print("Position   Word   Same A/B   Other A/B")
    print(
        "Totals",
        e.local.a.count,
        e.local.b.count,
        e.external.a.count,
        e.external.b.count,
    )
    for d, w in visible(context, e.excluded):
        print(
            f"{d:+}",
            index.words[w] if w > 0 else "?",
            *(table.signed[(d, w)] for table in (*e.local, *e.external)),
        )
    print("Vote margins, positive for A and negative for B")
    for k, v in scores.items():
        print(k, v)
    print("Words at +1")
    for method, choice in e.write(context, scores).items():
        print(method, *sorted(index.words[w] for w in choice.words))
    print("Change the origin to the words after the gap")
    seen = {index.text[p + 1] for p in index.witnesses([e.mass], 1)}
    shifted = alternatives(e, context, seen)
    for method, choice in shifted.items():
        if method.endswith("_possible"):
            print(method, len(choice.words))
        else:
            print(method, *sorted(index.words[w] for w in choice.words))
    counts = preceding(index, index.encode(words[gap + 1 : gap + 4]), set())
    print("Leaders from the right, then counts nearby in all, A and B")
    for w in sorted(shifted["free_right"].words):
        print(
            index.words[w],
            counts[w],
            e.pool.unordered[w],
            e.local.a.unordered[w],
            e.local.b.unordered[w],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    prompts = parser.parse_args().prompt
    articles = Deck(Index(ROOT / "index"))
    for text in prompts:
        ask(articles, text)
