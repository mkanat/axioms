# What can we write from another version of a page?

An interval in one paragraph may open or close in another. An old sequence may
survive word for word, appear at another position, acquire different occupants
or disappear entirely. [Similarity from Symbols](../../symbols.md) suggests
using these observations of Mass and position to learn about Mobility. If two
Masses exchange places, it also raises a question about their Meaning in those
uses.

These studies take an article, a paragraph, a phrase, a word or an individual
letter as the component under analysis. They ask different questions about the
same [two Wikipedia extractions](../corpus/revisions/README.md). The distinction
that matters most when comparing answers is **what the writer could see**.

The [joint record](../corpus/revisions/release.sha256) lists the procedure
digests fixed before the revision studies opened the test comparison.
Development suggested several follow-ups. Their individual plans distinguish
those questions from the initial ones.
[Verification](../corpus/revisions/reproduce.md#check-the-shared-procedures)
checks the recorded versions without opening the private text.

## Choose a question

| Study                                                            | Evidence at the time of writing or alignment                                            | Question                                                                                        |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| [Moving Collections](movement/plan.md)                           | Earlier text on another page, with no later prompt                                      | Can repeated displacements suggest a change, including a different paragraph length?            |
| [Spelling](spell/README.md)                                      | Earlier tokens and character relationships inferred from other uses                     | Can the relative positions of characters help rewrite a larger Collection?                      |
| [Meaning](meaning/README.md)                                     | Corresponding positions observed across versions                                        | When are recurring substitutions evidence of shared Meaning? What can a third occupant tell us? |
| [Reusing changes](reuse/README.md)                               | The introduction before and after, then the remaining earlier paragraphs                | Which later uses should change in the same way, if any?                                         |
| [Continuation](continuation/README.md)                           | Earlier paragraph and a prefix of the later one                                         | What comes next? Can the writer continue for several positions using its own output?            |
| [Locating a hidden Mass](locations/README.md)                    | Both versions with spelling families concealed but all positions preserved              | Can a newly located occurrence become the origin for locating another one?                      |
| [Constructing a complete passage](locations/construct/README.md) | Earlier text and a later passage with possible omissions of unknown number and location | What, if anything, should be inserted, and which lengths remain possible?                       |

The last two experiments deliberately alter what is visible. A complete
restoration there does not imply that a writer could have generated those words
given only a prefix. The continuation study has a different advantage. The
earlier paragraph can already contain much of the desired continuation.

A [further construction test](locations/construct/observations/README.md) uses
repeated observations of another kind. When the same interval was filled on
other pages, did it stay filled across versions? Can that help decide whether to
leave an interval empty in the current paragraph?

## Try three questions about the same words

These invented examples need Python 3.12 or later and no downloads. Run them
from the repository root.

```sh
python3 -m ai.training.revisions.reuse \
  --pair 'The train is heading to the Westside station.' \
         'The train is heading to the West Side station.' \
  'The train is heading to the Westside platform.' \
  'Another line stops at Westside.'
python3 -m ai.training.revisions.locations.construct \
  'The train is heading to the West Side platform.' \
  'The train has reached the Side platform.'
python3 -m ai.training.revisions.spell 'West Side platform is open .' 'west'
```

The first writer has seen a single correction from `Westside` to `West Side`.
Eight other positions support it in the phrase about the platform. None do in
the phrase about another line, so that occurrence stays unchanged.

The second writer receives the corrected paragraph and a different account of
the train's progress. It proposes `The train has reached the West Side platform`
by inserting `West` between two aligned origins, `the` and `Side`. The evidence
also permits declining the insertion.

The last writer gets only `west` as the new opening. It can follow the earlier
spelling with `Side`, or carry the observed initial-letter change forward and
write `side`. The comparison illustrates a reason to keep the evidence about
spelling separate from a judgment about what the name refers to.

## Which examples count?

The **first paragraphs** come from pages with extracted text in both releases.
The first earlier and first later paragraph are paired by position even where
they share no words. There are 6,145,904 such training pages. Compare an
earlier-only writer with **keeping the paragraph**. That simple action already
succeeds on 3,172,809 of them. A test that selects changed paragraphs after
seeing the answer removes every one of those easy successes and hides the cost
of unnecessary changes.

The **matched paragraphs** include other positions on those pages. They share at
least three disjoint Collections of three consecutive Masses, in order, covering
at least three fifths of each paragraph. Each paragraph must favor the other
over any alternative by at least two Collections. There are 31,396,804 training
matches, of which 9,618,350 differ. This provides a large supply of examples of
correspondence. It also deliberately selects surviving writing. A test
restricted to these matches asks a conditional question. 4,924,944 training
matches also occur in the first-paragraph comparison. Keep the two sets
separate.

The page ID determines the training, development or test partition for **both**
releases. It cannot prevent unrelated pages from repeating a name, phrase or
whole passage. The [corpus checks](../corpus/revisions/checks.md) compare
different assignments of paragraphs and ask two independent model readers
whether corresponding passages retain their assertions. Reading the same passage
and preserving every claim are distinct judgments.

## What changed?

Each observation compares the tokenized text extracted in November 2023 with
text from a May 2026 release. These are two observations of a page. The first
extract can contain lists or headings. The later one collects prose in nested
sections. The earlier material has no precise revision ID. Different rendering,
templates or selection can produce different text even when a new page edit
cannot explain it.

For instance, the later version's reported modification day falls before October
2023 on 456,083 shared training leads. Of these, 40,458 differ. The
[date check](../corpus/revisions/README.md#what-a-difference-means) also
reserves the intervening months around the earlier release. Dates are for
checking answers afterward. An exact recovery establishes agreement with the
later extraction. Interpreting it as improved writing, a prediction of an
editor's decision or an inference of Meaning requires further evidence.
