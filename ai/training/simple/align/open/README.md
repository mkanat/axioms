# Finding a second account of a subject

Can the [same alignments](../direct.md) find a linked introduction when almost
all of the English alternatives come from outside the paired collection? How
often does a seemingly strong alignment lead to a different page when the linked
one is absent? The [plan](plan.md) specifies the questions and comparisons, with
a [checksum](before.sha256) from before the study.

In [calibration and development](pilot.md), about three in four Simple
introductions found the linked page among more than five million English
alternatives when the frequency ceiling grew with the collection. Hiding the
opening and many names and numbers reduced that proportion to about one in five.
When we withheld half the linked pages, even a unique agreement in both
directions often led to the wrong page.

## The alternatives

Of 6,249,159 ordinary English training introductions, 937,480 belonged to the
calibration and reserve allocation by page ID. Another 171,811 belonged to
paired training. We excluded both groups before decoding the text. The remaining
**5,139,868** introductions supplied 236,125,319 positions within the
96-position limit and 2,828,972 distinct lexical spellings after folding case.
These same alternatives entered every expanded run. A page from this collection
may still describe a closely related subject.

With everything visible, the search can use any spelling containing a letter or
digit. The hidden condition keeps lowercase alphabetic tokens only, removes the
first four positions and all recurrences of their spellings, and preserves the
original positions of the remaining tokens. Apply the rule independently to both
paragraphs. A gap never joins two words into an adjacent pair.

The main rule, `places`, first counts shared qualifying spellings and adjacent
pairs. It breaks ties by the least sum of the two paragraph frequencies of any
such origin, then by how many distinct first occurrences can line up at a single
signed offset, then by the total number of distinct spellings shared. The
[other rules](../direct.md) use the same proposed alternatives. A match means
choosing the ordinary page linked by the
[independent item evidence](../../../corpus/simple/plan.md). This task tests
recognition of a shared subject. An individual word's Meaning can remain
ambiguous even in two accounts of that subject.

## Reproduction

Follow the [corpus instructions](../../../corpus/simple/plan.md) and the
[direct study](../direct.md) first. Use an empty
`tmp/symbols/simple/align/open/` directory for a fresh run. From the repository
root, verify the [fixed programs](decisions.sha256), run the synthetic checks
and prepare the common alternatives once.

```bash
sha256sum -c ai/training/simple/align/open/decisions.sha256
python3 -m unittest ai.training.simple.align.open.test_cache ai.training.simple.align.open.test_search
python3 -m ai.training.simple.align.open.cache
```

For each split independently, substitute `calibrate`, `dev`, `reserve` or `test`
below.

```bash
python3 -m ai.training.simple.align.open.search calibrate
python3 -m ai.training.simple.align.open.report calibrate
python3 -m ai.training.simple.align.open.check calibrate
sha256sum -c ai/training/simple/align/open/results/calibrate.answers.sha256
```

The [publication step](publish.py) saves every aggregate row and the pre-scoring
checksums. To read the reports without downloading either corpus, verify the
[pilot archive](pilot.sha256) and decompress the two TSV files to standard
output. To regenerate the archives after a new run, use
`python3 -m ai.training.simple.align.open.publish calibrate`.

```bash
sha256sum -c ai/training/simple/align/open/pilot.sha256
xz -dc ai/training/simple/align/open/results/calibrate.report.tsv.xz
xz -dc ai/training/simple/align/open/results/calibrate.transitions.tsv.xz
```

The [filter](cache.py) reads raw LF-delimited records. Only the first field of
the two training rosters is used, for exclusion. The [preparation](search.py)
translates spelling IDs with the direct study's list of folded words. The
[search](search.cpp) receives the two piles of positions, a list of active
Simple rows, the extra English positions, a table translating their spelling
IDs, and the number of added rows. Its private ordering uses a Fisher–Yates
shuffle driven by `mt19937_64` with seed 873021 and rejection sampling. Every
method uses the same English ordering.

The search counts a spelling or adjacent pair once per row. Its first pass
counts support for every origin appearing in at most 64 Simple rows. Its second
pass compares every candidate sharing a qualifying origin with an active
question. This lets it stream the English paragraphs twice per projection. For
reverse confirmation it keeps the current winning English text and checks all
Simple candidates sharing a qualifying origin with that text.

The [scorer](report.py) checks the saved choices against `out/sealed.sha256`
before reading the row identities. An [independent calculation](support.py) uses
the recorded strengths to score the linked pairs by set intersection. The
[aggregate checks](check.py) compare every original panel against the direct
study, including ties, abstentions and admission. The
[synthetic tests](test_search.py) compare every condition with direct
enumeration and run prediction with both answer files removed. The
[filter tests](test_cache.py) include invalid UTF-8 in excluded rows to check
that decoding happens after the exclusions.

The two tab-separated reports for each split stay in its own directory.
`report.tsv` uses the [direct fields](../direct.md), with `outsider` counting
chosen English rows from the added collection. Reverse checks are blank for
every method except `places`. The extra `mutual4` and `mutual8` restrictions
require unique reciprocal winners with at least four and eight shared qualifying
origins respectively. `fresh` excludes missing openings and whole-introduction
overlap with paired training or any addition. `separate_fresh` additionally
requires the direct study's `separate` test. `transitions.tsv` counts losses and
gains on the same questions between the two conditions named on each row.
