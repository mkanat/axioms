"""Count rules contributing new matches, and try the conservative fallback."""

from __future__ import annotations

import csv
from collections import Counter

from ai.training.allpairs.expansions.discover import OUT


def main() -> None:
    """Summarize trace fields for each link type."""
    with (OUT / "test.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    for channel in ["direct", "indirect"]:
        part = [r for r in rows if r["channel"] == channel]
        gains = [r for r in part if not r["direct"] and r["family"] == r["target"]]
        novel = [r for r in part if r["raw"] == "0" and r["family"] == r["target"]]
        rules = Counter(r["rule"].split("key=")[1] for r in novel)
        print(
            channel,
            "fallback additional types, rows, unseen types",
            len(gains),
            sum(int(r["rows"]) for r in gains),
            sum(r["raw"] == "0" for r in gains),
        )
        print(channel, "novel rules", len(rules), rules.most_common())


if __name__ == "__main__":
    main()
