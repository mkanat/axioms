# Check which replies are actually new

The [plan](plan.md) separates two questions. Does a writer change the literal
decision? Does that change use a six-position Collection absent from all prose
available at the cut? A writer can do the first by selecting a different
occurrence from the training text or borrowing from the current article.

The check uses [only recorded outputs](../../files.md) and the underlying
case-folded positions. It reads the author's words solely for evaluation.

The [development results](development.md) distinguish familiar sixes, new
combinations and recoveries absent from all supplied text. A separate
[partition check](construction.md) asks how many familiar pieces would suffice
to construct each correct new combination.

## Reading the records

- The [exact search](exposure.py) gives every listed opening a turn, even when
  the chosen and default replies coincide. It uses the
  [same direct comparison](../scan.cpp) as for authors. Each positive match is
  checked again against the integer stream.
- Among complete sixes, **absent** means no occurrence anywhere in training.
  Split these into three disjoint groups by first occurrence. **Earlier** covers
  completed paragraphs of the same article. **Opening** covers the current
  paragraph up to and including the visible last word. **Unsupplied** means
  neither of those contains the six. No appearance in another article of the
  evaluation partition is available to the writer.
- **Both complete** counts requests with six real tokens on each side of the
  comparison. The exact-match columns count whole-reply equality with the
  author, equality on answers absent from training, and equality on answers
  absent from all supplied text. The **author absent** column counts training
  absences among requests where both replies are complete.
- [Shorter Collections](pieces.py) use the same width criterion as the
  [author analysis](../plan.md). Each complete answer absent from training has
  width at most five. For a large batch the
  [sequential implementation](stream.py) records every piece directly in a
  training pass. The original postings lookup then checks a fixed sample.
- The separate [cell comparisons](../pairs/plan.md) use only listed openings
  with five or more visible Masses, sampled as described in the plan. In the
  [paired comparison](report.py), wins mean that the switched writer has more
  support across the cut than its literal fallback. The `reply_longer` and
  `fallback_longer` rows condition on which reply initially agreed with more
  consecutive author positions. Identical and incomplete replies have their own
  counts outside that panel.

## Implementation and checks

The direct search concatenates requested sixes from the source ledgers in
command-line order. Results remain separate for each ledger. The working
directory is `tmp/symbols/prose/overlap/replies/<split>/<names>`, with names
joined by hyphens. Its `positions` file holds one unsigned four-byte training
start per listed complete reply, zero if absent. The corresponding `earlier`
file inside each named subdirectory holds one unsigned four-byte first local
start per reply **absent from training**, zero if unsupplied. A separate
`emitted.six` includes every sampled request, with the standard short-answer
marker. The [driver](run.py) batches the scans. Each ledger has its own
unchanged sample and pairings across reply streams.

```bash
sha256sum --quiet -c ai/training/prose/overlap/replies/before.sha256
python3 -m unittest ai.training.prose.overlap.replies.test_replies
```

Unit tests include direct comparisons on all 729 six-position replies over a
three-Mass vocabulary, every width from zero to six, and the full sequence of
visible positions in a small article with repeated passages. Separate pilot
fixtures exercised 10,293 complete replies across three default writers. A
direct enumeration of their 53,274 distinct pieces in the small training text
and a fresh search of each eligible supplied opening gave the same first
training positions, source categories and piece widths.

## Full ledger runs

The fixed [exposure procedure](before.sha256) applies to all ledgers. The
[batch wrapper](batch.py) includes two additional ledgers with different
fallbacks. During the development run, after counting how many proposals were
unsupplied and before processing their piece widths, we replaced the wrapper's
repeated random posting searches with a single sequential
[training scan](contiguous.cpp) for the same questions. This changes the
retrieval order. Each answer still uses exact ordered membership at all 15
contiguous intervals of size two through six, and the original vocabulary table
for singletons. The original [posting search](pieces.py) remains available and
is run independently on every 4,093rd unsupplied answer.

The new scan records all 15 first positions, checks every positive witness again
against the raw integer stream and verifies that every observed part has its
shorter parts. `questions` contains the unsupplied replies in the same six-ID
format. `hits` has fifteen training starts per question in increasing order of
start, then length, within the question. The primary run checked 10,953,520
positive witnesses across 17,488,845 requested intervals. On the
[pilot](pilot.py) the two methods gave identical width counts. The pilot also
checked the exact first witnesses of all unsupplied intervals against direct
enumeration. The [small-vocabulary test](test_stream.py) includes all 4,096
possible six-position strings with three known and one unknown Mass.

From the repository root, use the completed [prose streams](../../files.md),
[exposure tables](../README.md), both literal ledgers and all named proposal
files. Run each batch only after all its proposal files are complete. The
[group list](groups.py) gives the precise paths and fallbacks. The last two
commands per batch also use saved questions and hits.

```bash
p=ai/training/prose/overlap/replies
for group in before secondary partners support specific assembly; do
  sha256sum --quiet -c "$p/$group.sha256"
done
python3 -m unittest ai.training.prose.overlap.replies.test_replies ai.training.prose.overlap.replies.test_stream ai.training.prose.overlap.replies.test_assembly
python3 -m ai.training.prose.overlap.replies.pilot
for action in run audit report pieces; do
  python3 -m ai.training.prose.overlap.replies.batch "$action" dev
done
python3 -m ai.training.prose.overlap.replies.partners dev
python3 -m ai.training.prose.overlap.replies.support dev
for batch in primary partners support; do
  python3 -m ai.training.prose.overlap.replies.exact dev "$batch"
  python3 -m ai.training.prose.overlap.replies.assembly dev "$batch"
done
python3 -m ai.training.prose.overlap.replies.retained dev
sha256sum --quiet -c "$p/opportunity.sha256"
python3 -m unittest ai.training.prose.overlap.replies.test_opportunity
python3 -m ai.training.prose.overlap.replies.opportunity dev
```

The concentrated comparisons use different samples for different writers. The
[joint comparison](joint/README.md) asks what remains when competing choices at
an opening already satisfy the specified signed pair conditions.
