"""Split only development pages again to exercise the complete writing protocol."""

from __future__ import annotations

from ai.training.revisions.meaning.evidence import run
from ai.training.revisions.meaning.positions import DATA, PAIRS, keep, windows
from ai.training.revisions.meaning.requests import apply, ask, paths
from ai.training.revisions.meaning.sample import gather


def main() -> None:
    """Assign page numbers divisible by four to the rehearsal questions."""
    held, training = paths("pilot")
    for dest in held, training:
        dest.mkdir(parents=True, exist_ok=True)
    with (
        (DATA / "dev" / "windows").open("rb") as data,
        (held / "windows").open("wb") as future,
        (training / "windows").open("wb") as source,
    ):
        for line in data:
            page = int(line.partition(b"\t")[0])
            (source if page % 4 else future).write(line)
    sample = training / "paired"
    with (PAIRS / "dev.pairs.tsv").open("rb") as rows, sample.open("wb") as f:
        for line in rows:
            if int(line.partition(b"\t")[0]) % 4:
                f.write(line)
    keep(windows(training), training)
    run(training, "count")
    gather(sample, training)
    run(training, "compare")
    run(training, "choose")
    print(ask(held, training), "held-out changes")
    apply(held, training)


if __name__ == "__main__":
    main()
