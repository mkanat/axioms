# Replaying the reference check

Obtain the [paragraph ballots](../reproduce.md),
[link files](../../../../corpus/links/README.md) and shared
[text and exposure indexes](../../../files.md). Use Python 3.14, C++20 and a
little-endian host. Run from the repository root.

```bash
set -e
a=ai/training/prose/opening/interior/meaning
p=ai.training.prose.opening.interior.meaning
t=tmp/symbols/prose/opening/interior/meaning
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_meaning"
mkdir -p "$t"
for s in dev test
do
    python3 -m "$p.run" "$s" align > "$t/$s-align.txt"
    sha256sum "$t/$s.align" > "$t/$s.frozen"
    python3 -m "$p.run" "$s" labels > "$t/$s-labels.txt"
    python3 -m "$p.audit" "$s" > "$t/$s-audit.txt"
    python3 -m "$p.report" "$s" > "$t/$s-report.txt"
    sha256sum -c "$t/$s.frozen"
    for k in align labels audit report
    do
        cmp "$a/$s-$k.txt" "$t/$s-$k.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
```

## Separate the stages

[Alignment](align.cpp) reads original opening sites, active ties, positions and
spelling IDs. It counts forward and reverse displacements by adding one vote for
each matching pair of positions, then looks up both counts for each shared
alphabetic occurrence. All matching positions, including punctuation, contribute
to the votes. The positions being compared are subtracted from both counts. No
link files are needed.

[Attachment](labels.cpp) uses the
[shared parser](../../../returns/shorter/labels.hpp) and the labels of the
author and training paragraphs. The authors' destination table tells us whether
each author link has a confirmed page. Development uses only its own target
directory. Equality between a training and author destination requires exact key
equality. Other training keys may include unresolved titles. Neither stage needs
to recover a heading, page title or destination for a new occurrence.

[Replay](audit.py) takes the first and every 997th active cut thereafter.
Additionally take the first 24 opportunities for each of the four ambiguous
comparisons on confirmed author links, where available. Direct Python counts
check all scores and labels at the selected openings. The
[synthetic example](test_meaning.py) changes all the hidden words and reverses
the reference decision. The placement table must remain identical. It also
checks repeated references from one article and a truncated ledger.

## Binary layouts

All positions and addresses are zero-based. All fields are little-endian
unsigned 32-bit integers.

- `.align` records each active cut as request, row, first position of J,
  exclusive stop of J, right trim and count of alphabetic positions in J. Each
  such position follows as position in the paragraph, word ID and number of
  offers. Each offer gives site, absolute token address in the training text,
  flags, M−1, the two centered counts excluding the center, the two
  immediate-neighbor counts, best S anywhere and absolute length difference.
  Site flags mark contributors to a tied leader (1) and the actual site
  supplying Tie's earlier answer (2). Where several sites include the same
  physical training occurrence only the first site's record and flags remain.
- `.labels` contains a question per alphabetic start of a fully enclosed author
  link. Each gives request, paragraph row, position, article number, word ID,
  label width, destination key, flags and number of offers. Flags mark confirmed
  page (1), the common shared-text screen (2) and first paragraph (4). Each
  offer repeats the earlier ten fields with training row, article number,
  destination key, label width and flag for equal displayed words appended.
  Missing or incompletely enclosed labels use zero in the last three fields.

## Reading the report

- `coverage` counts eligible starts, those with any same-spelling donor, those
  with a label in the chosen relation and those with a matching destination
  available there. The next rows report labels and matching labels at each
  method's single highest-ranked occurrence before requiring labels on the
  training side. `tie_site` chooses the greatest centered agreement on the
  original selected site if available.
- `panel` restricts to occurrences with the indicated kind of label. `single`,
  `display`, `start` and `different` follow the [plan](plan.md). `all` uses
  confirmed author pages. `unconfirmed` reports the other cases separately.
  `ambiguous` requires two or more observed destinations across at least two
  training articles. `main` keeps the first such opportunity per physical author
  position. `first_page` keeps the first qualifying opportunity per article.
  `leaders` uses only sites contributing to a leading proposal before applying
  the ambiguity and first-position conditions. The screens and paragraph
  locations use `main`.
- The columns after the group name count comparisons, articles, distinct
  spellings, maximum occurrences of one spelling, availability of the correct
  key, repeated keys within and across training articles, articles supplying
  competing keys, any donor jointly maximizing centered forward and reverse
  counts, cases where the forward maximum wins or ties, a positive forward score
  and equality of M for the two choices. Counts of repeats and conflicts are
  numbers of comparisons exhibiting that property.
- The rule rows give total opportunities, correct centered choices, correct
  alternatives, changes in chosen key, gains, losses, positive and negative
  article counts, largest and smallest nonzero-pair article totals, then the
  last four by spelling. An article or spelling with offsetting gains and losses
  can have total zero. `mass_order` compares the two directions after first
  maximizing the unpositioned count. `far_order` compares them excluding both
  immediate neighbors. `majority` restricts to cases with a strict majority
  after taking only the first labeled occurrence per donor article. This
  diagnostic is the only one using destination keys to choose an answer.
