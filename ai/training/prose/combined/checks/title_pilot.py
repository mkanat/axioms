"""List all pilot labels directly and compare display identities and destination sets."""

from __future__ import annotations

from ai.training.prose.combined.checks.report import numbers
from ai.training.prose.combined.checks.run import Trial
from ai.training.prose.combined.checks.titles import Displays


def verify(t: Trial) -> None:
    """Scan displays without using the C++ reader, lookup cache or packing format."""
    if not t.pilot:
        raise ValueError("Use on the small rehearsal only")
    seen = Displays(t)
    seen.validate(t)
    lookup = {words: key for key, words in enumerate(seen.words)}
    actual: list[dict[int, int]] = [{} for _ in seen.words]
    starts = numbers(t.home / "links" / "index" / "starts")
    pages = numbers(t.home / "prose" / "train" / "pages")
    train = numbers(t.home / "links" / "index" / "text")
    n = matched = 0
    with (t.base / "links" / "train.links.tsv").open(encoding="ascii") as f:
        for line in f:
            row, a, b, key = map(int, line.split("\t")[:4])
            if row >= len(pages):
                break
            n += 1
            words = tuple(train[starts[row] + a : starts[row] + b])
            if words in lookup and pages[row] not in seen.exclude:
                labels = actual[lookup[words]]
                labels[key] = labels.get(key, 0) | (1 << (pages[row] % 2))
                matched += 1
    message = f"{n} retained training links, {matched} qualifying links, {sum(map(len, actual))} display-title pairs"
    if message != seen.summary or actual != seen.destinations:
        raise ValueError("Different training label sets")
    print(message)
    (t.work / "title_pilot.log").write_text(message + "\n", encoding="ascii")


if __name__ == "__main__":
    verify(Trial("dev", pilot=True))
