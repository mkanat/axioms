"""Build a local, self-contained page for changing origins and tracing witnesses."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ai.training.corpus.prepare import ROOT
from ai.training.example.run import OPTIONS, ROWS

HERE = Path(__file__).parent


def sources(root: Path) -> dict[str, list[str]]:
    """Read optional training rows, keeping the document ID beside each one."""
    result: dict[str, list[str]] = {}
    for source in ("brown", "books"):
        directory = root / source
        if (directory / "train.txt").exists():
            text = (directory / "train.txt").read_text(encoding="utf-8")
            ids = (directory / "train.ids").read_text(encoding="utf-8")
            if len(text.splitlines()) != len(ids.splitlines()):
                raise ValueError(f"Rows and document IDs disagree in {directory}")
            result[source] = [text, ids]
    return result


def render(corpora: dict[str, list[str]]) -> str:
    """Inline local files and quote the text safely inside a script element."""
    data = {"corpora": corpora, "rows": ROWS, "options": OPTIONS}
    html = (HERE / "view.html").read_text(encoding="utf-8")
    for name in ("styles.css", "model.js", "view.js"):
        html = html.replace(f"/* {name} */", (HERE / name).read_text(encoding="utf-8"))
    encoded = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    return html.replace("DATA_HERE", encoded)


def main() -> None:
    """Print a local URL. No server is needed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper-only", action="store_true", help="Omit the corpora.")
    args = parser.parse_args()
    inputs = {} if args.paper_only else sources(ROOT)
    output = ROOT / "inspect" / ("paper.html" if args.paper_only else "index.html")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(inputs), encoding="utf-8")
    print("Included", "paper", *inputs)
    print(output.resolve().as_uri())


if __name__ == "__main__":
    main()
