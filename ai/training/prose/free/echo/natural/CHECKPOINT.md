# Handoff

Pilot complete. The full development scan has **not started**. The prose test
remains closed pending explicit release. Wait until the agreed shared I/O window
at 16:20 UTC for the large scan.

Six unit tests, Ruff, pyrefly, clang-format and the pilot audit passed. The
[pilot](reproduce.md) recorded 1,067 author opportunities, 105 repeated pairs
and 7,577 free draft pairs, including authors. Two independent searches verified
2,408 unique training queries. All 555 training sites matched direct
enumeration. Pilot totals are rehearsal only.

Run from the repository root with Python 3.12+, C++20, prepared paragraph
positions, overlap rows and sixes, and all three sealed original free panels.

```sh
python3 -m unittest ai.training.prose.free.echo.natural.test_natural
python3 -m ai.training.prose.free.echo.natural.run dev --publish
python3 -m ai.training.prose.free.echo.natural.audit dev --postings
# Only after release and equivalent test preparation
python3 -m ai.training.prose.free.echo.natural.run test --publish
python3 -m ai.training.prose.free.echo.natural.audit test --postings
```

The run automatically publishes sorted training-only answers and sites under
`tmp/symbols/prose/free/echo/natural/dev/cache/` for force. The parent writer
and reading join use `dev/repeats.tsv`. See [reproduction](reproduce.md) for
fields and hashes. Local scratch helpers in the same natural directory include
`quick.py dev` for rates and `PYTHONPATH=. python3 path/to/pick.py` for proposed
development illustrations outside the free panels. The study README and final
source freeze remain to write.
