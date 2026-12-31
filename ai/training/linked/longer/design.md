# Decisions before opening the longer test

[The earlier conditional completion study](../continuation/README.md) stopped
after accounting for the supplied words. It could extend the final Collection by
at most two unseen positions. Ask whether a wider interval, or an alignment
through an intermediate Collection, can supply what it missed.

## Fresh components

Use the [same component split](../../corpus/tatoeba.md), with only unlinked
training text for every observation in the tables. From development and test
remove **all** components used in the two preceding studies at every width and
sampling seed. Report three panels separately.

- Direct links between English IDs.
- Pairs with no direct link and a shared translation ID in at least two
  languages.
- Pairs with no direct link and a shared translation ID in exactly one language.
  This last group provides most of the difficult cases. A common translation may
  lose a difference between English utterances. Use an independent blind check
  of what the links and proposals convey.

In each panel stop the second utterance immediately after the **first changed
word**. Require tokens starting with letters or digits through this position in
both rows and a further lexical token in the target. The cutoff therefore varies
with the utterance. Use one source ID and target prefix per component per panel,
chosen by the fixed ordering in [panel.py](panel.py). Accept every ending linked
to that source with that prefix in the panel. Overlap across panels prohibits
pooling their totals.

## Primary comparison

Give a whole source and a prefix only, with no list of endings or information
about the length to supply. Count exact entire endings after case folding,
including punctuation. Compare the earlier `start` rule (`base`) and a rule
limited to three-word Collections on this **same** new inventory (`short`)
against the eight-word proposal (`wide`). Record wins and losses within
questions. Separate out the condition of greatest interest, where every
reference requires **at least three** hidden lexical positions with Masses
absent from the entire prompt. Also check the stricter case of three distinct
new Masses and the more frequent case of one or more.

1. Build a new table from `L X R` and `L Y R` where all left and right words and
   their order are preserved. Require two other words, one to eight in each of
   `X` and `Y`, two to eight distinct alternatives in a frame, different first
   and last Masses and at least one shared frame. Preserve the counts from
   frames with three remaining words and at most four options separately.
2. Account for the first changed Mass using an exchange of these Collections,
   keeping any extra words within the replacement and then appending the
   unchanged rest of the source. Prefer higher shared count, then higher
   coverage. Keep the earlier answer if it used a movement at Start, insertion
   or deletion. Otherwise require the new choice's coverage to exceed the
   previous exchange's, or zero if none. Compare alternate rules prioritizing
   coverage or spelling, requiring repetition or narrower frames, and requiring
   reverse lookup to return the original form. Also try ignoring the earlier
   evidence when any wide proposal exists.
3. When two forms each share at least two positions with a third, try that third
   form as a new origin. Prefer the greatest smaller coverage, then the greatest
   smaller count. Keep a comparison allowing only changes absent from all direct
   offers. Compare to using a **different** origin of the same length and
   similar frequency and number of partners in the second step. Use the original
   scramble and four further independent orderings of that same stratification.
   Check cases where both methods made a proposal. Also try using these offers
   only when the earlier system fell back on copying.
4. Compare identical questions with two additional words exposed, requiring one
   unique reference word sequence, two lexical tokens in those positions and a
   further lexical token. Score the same residual suffix with the earlier first
   two guesses ignored, with the two words supplied, and with those two words
   supplied in reverse order. The reversed condition is a perturbation, often
   ungrammatical. No reference information from the longer version goes into the
   shorter one.

Use [audit.py](audit.py) to check whole-row copying, close neighbors and
concentration in repeated changes. Recheck the new-word condition without any
rows owned by CK and without apostrophes. Keep the main results inclusive.

## Blind check

Draw in fixed digest order, without reuse across cohorts, up to 50 each.

1. One-language references requiring three or more new lexical positions.
2. Cases where `wide` supplied at least three such positions.
3. Other cases where `wide` changed the earlier output.
4. Different proposals via the common and scrambled origin, both excluding
   direct offers.

Two independent agent sessions per side see only a source and a candidate
utterance in shuffled order. Assess natural English and preservation of the
original statement, instruction or question, with both readers required for
credit. For the first three cohorts compare `wide` against `base`. For the
fourth compare the unseen proposals through true and scrambled origins. A third
pair reads the corresponding lowest-ID reference. The sessions share a model.
These diagnostic judgments supply no training input.

## What development showed

We explored various priorities and ways to keep earlier answers. Widening alone
appeared to offer little. On 6,170 one-language questions, `base`, `short` and
`wide` got 2,399, 2,463 and 2,470 correct. Only seven of 777 targets needing at
least three new lexical positions could be reached anywhere among the wider
direct offers. The rule selected three. Two-step changes without direct support
came out ahead of the scrambled control on some questions, with few successes in
either case. Two further words improved the same suffix from 1,579 to 1,940
correct among 3,920 one-language comparisons.

The [frozen file list](freeze.sha256) records the code and these decisions
before the longer test. This is a development record without an external time
stamp.
