# Checking a repeated Collection

The link in the frozen plan refers to
[Combining the Matrices](../../../../../symbols.md#4-combining-the-matrices).
The question uses the displacement of a six relative to an earlier copy of
itself in one paragraph.

Use the repository root with Python 3.12 or later and a C++20 compiler. Prepare
the [shared integer paragraphs](../../../files.md), the
[overlap records](../../../overlap/) and the three
[original free panels](../../plan.md) first. This check measures issued drafts.
It neither chooses a reply nor changes any of those files.

```sh
p=ai/training/prose/free/echo/natural
sha256sum --quiet -c "$p/design.sha256" "$p/interval.sha256"
python3 -m unittest ai.training.prose.free.echo.natural.test_natural
python3 -m ai.training.prose.free.echo.natural.run dev --pilot
python3 -m ai.training.prose.free.echo.natural.audit dev --pilot --postings
```

The pilot uses the [small corpus](../../../pilot.py) for both roles. Remove
`--pilot` on both commands to use an entire partition. The selected training
data remain the same for every full run. Local outputs go under
`tmp/symbols/prose/free/echo/natural/`, with separate `pilot`, `dev` and `test`
directories. Add `--publish` on the full `run` command to put just the compact
tables and digests next to this file.

```sh
p=ai/training/prose/free/echo/natural
d=tmp/symbols/prose/free/echo/natural/dev
python3 -m ai.training.prose.free.echo.natural.run dev
python3 -m ai.training.prose.free.echo.natural.audit dev --postings
python3 -m ai.training.prose.free.echo.natural.check "$p/dev"
sha256sum --quiet -c "$p/dev/counts.sha256"
sha256sum --quiet -c "$p/dev/results.sha256"
sha256sum --quiet -c "$d/inputs.sha256"
sha256sum --quiet -c "$d/cache/cache.sha256"
```

To [trace one author opportunity](show.py), give the paragraph ordinal, the
start of the second six and d, counting both positions from zero. This example
uses the rehearsal.

```sh
python3 -m ai.training.prose.free.echo.natural.show dev 59 10 8 --pilot
```

The original paragraphs are by
[Wikipedia contributors](../../../../corpus/links/README.md) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The trace shows
tokenized intervals with titles and revision links for attribution.

## How to check for absence

[Gather](gather.py) enumerates equal initial triples within 30 positions in the
same paragraph. It also inspects every draft, including empty answers and
answers without a repeat. It verifies the published hashes of the input files.
Given an eligible pair at starts i and j, use the positions i through j−1
followed by the original G. This gives a proposed interval of length d+6. It is
identical whether the author went on to complete that six or wrote something
else. For overlapping sixes, the already visible positions agree where they
overlap. The [plan](plan.md) gives the visibility requirements.

[Observe](observe.cpp) reads only these proposed intervals and the training text
and starts. It indexes the questions by exact Mass identities. A hash collision
can cause extra comparisons. Every actual match must agree in all specified
positions. For any G and each of its two triples, an occurrence at p has
distance p−q from the preceding occurrence q. Move every earlier distance at q
by that amount and include q itself. Forget all distances greater than 31 and
reset the set at each paragraph boundary. Taking the union across all
occurrences gives every observed distance from 1 through 31, including
overlapping pairs.

For each requested d with a full repeat, compare the actual d+6 positions with
the proposed ones. Compare intervening Masses with the first such occurrence to
detect a second different interval. At each first G, independently look forward
d positions for a matching beginning of G and six available positions. This last
check implements the [partial question comparison](interval.md).

[Audit](audit.py) visits every candidate distance directly to reconstruct the
author's opportunities, the complete repeats in the drafts and the query stream.
It checks every reported training address in the original integers. The separate
six-position exposure search provides an independent first address or absence
for every eligible G after position zero in a paragraph. For every free repeat
the audit builds explicit lists of occurrences in the limited supplied article
and compares the resulting six flags. The pilot does the same for **all** ten
fields of every unique training query, including negative answers. With
`--postings`, a separate search in the
[position lists](../../../../completion/index.py) retrieves every occurrence of
both triples and enumerates all pairs at most 31 apart. It checks all unique
pilot questions and every 1,021st unique full question from zero. This is a
deterministic spot check of the larger index.

## Reading the compact tables

The [count check](check.py) needs just the seven compact tables. It reconciles
the pair counts with their distance and question denominators, checks nested
supports and compares all pairs and first pairs with whole drafts.

All figures are counts. The three disjoint paragraph classes are `marker`,
`sparse` and `plain` as defined in the [plan](plan.md). Other scopes can
overlap. `clear_plain` requires a plain row that shares neither its entire text
nor a run of 32 positions with training. `clear_letters` additionally requires
six alphabetic Masses in G. `head` counts only starts of repeated runs, and
`clear_head` restricts these to `clear_plain`.

- **base.tsv** counts all paragraphs and the distinct articles that supply them,
  including paragraphs too short for the question. `possible` counts all pairs
  with both full sixes, regardless of whether any positions match.
- **distances.tsv** splits this denominator by d. On L real positions there are
  `max(0, L−d−5)` pairs at d. `three` and `five` count matching beginnings with
  the first G fully visible at the question. `three` is zero at d = 1 and 2 for
  that reason. The remaining counts concern full repetitions.
- **repeated.tsv** describes all pairs of actual repeated sixes. `overlap`
  counts d below six. `heads` counts starts of runs. The final columns show how
  many articles, rows and distinct sixes contributed, and how many pairs the
  largest one and largest ten of each contributed.
- **forecasts.tsv** gives separate rows after three and five matches. `apart`
  takes disjoint sixes, `overlap` overlapping ones. `repeat` and `other`
  partition the six-real opportunities. `short` counts openings with the
  required matching beginning but fewer than six real positions before End. Add
  these to the denominator to count them as misses. `first` takes each article's
  first qualifying disjoint six-real opportunity in the given scope. Divide the
  repeat count in a column by the corresponding total over outcomes for the
  completion rate given that column. Divide the same repeat count by all repeats
  in that row for the share that requiring this evidence would preserve.
- **matched.tsv** takes disjoint six-real opportunities. Retain just Gs with
  occurrences of both directions of disagreement. Here `exact` and `near` count
  these respective disagreements and `_hits` counts their completions. The final
  three counts give one vote per G by comparing its two fractions.
- **panels.tsv** counts each original free trial. `repeated` counts drafts with
  a repeat. `pairs` counts the pairs themselves. The three `disjoint_` columns
  apply the same six-real questions to the actual output. `common_positions`
  sums the shorter length of writer and author at each opening. Through that
  many positions, `common_possible` is the pair denominator, `common_pairs` and
  `author_pairs` the respective repeat totals. The final three columns count
  openings where both repeat or only one does.
- **support.tsv** counts all actual pairs per method or the first per draft
  ordered by second start, then smaller d. T uses only training. H uses only
  earlier supplied paragraphs and the visible prefix, even for writers that did
  not use this text. `either` takes the union per question, so the two halves
  have to qualify together in T or together in H. `on_path` counts cases where
  all real Masses written through the second six match the author.
  `on_path_exact` additionally requires the exact displacement.

### Evidence columns

The fields `seen`, `any`, `exact`, `near`, `halves` and `literal` answer the six
questions in the [plan](plan.md) in order. `near` accepts either neighbor
including 31 at d = 30. `any` stops at 30. `exact_only` and `near_only` exclude
agreement between exact and near. `left` and `right` check each constituent
triple individually. `halves_unseen` requires both while G itself is absent.
`asked` and `varied` follow the [additional checks](interval.md).
`varied_literal` is the intersection with intact copies. `exact_only_new`
requires exact-only support and excludes intact copies. `near_only_asked` counts
neighbor-only cases with a witnessed partial question. Only observed categories
receive rows.

## Local records

The large `repeats.tsv` identifies each pair by sample, request number, writer,
zero-based second start within the new output and positive d. Training flags
have the six names above. The corresponding `h_` columns use the supplied
article. `row_kind` refers to the original paragraph. `letters` counts
alphabetic Masses in the generated or author G as appropriate.

Only `cache/` is intended for reusing a training search in another experiment.
It contains the sorted distinct proposed intervals and their training answers.
The **choice of questions** comes from this study, so a writer must state its
own complete question independently. [Look it up](cache.py) with the exact tuple
of d+6 IDs. A missing key is an error. A question absent from the cache says
nothing about training. Do not use counts of keys, other questions or order in
the file to supply any evidence. The full local records outside this directory
include withheld outcomes.

The scanner uses four-byte little-endian unsigned integers. Each question is its
length followed by those real IDs. Each corresponding answer has ten integers.
They give G's count and first start in training, three distance sets (G, left
triple, right triple), the first start of an exact displacement, the first start
of an intact interval, two indicators for a matching beginning of three and
five, and the indicator for differing intervening Masses. Addresses are absolute
offsets in training, zero for absence. Distance sets use bit d for displacement
d and leave bit zero clear.

The additional `cache/sites` serves the companion writing experiment. For each
queried G it gives **every** occurrence of G followed at displacement s from 6
to 31 inclusive by the first three positions of G. This includes displacements
never asked for that G, as well as cases with just three through five real
positions left. Each record has three integers in order, the absolute training
start of G, s and the zero-based training paragraph number. The order is by
start and then by s. The pilot audit independently enumerates all these sites.
