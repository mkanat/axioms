# Does the document still help after seeing many more positions?

This is a follow-up to [the passage experiment](../README.md). Its WikiText
results at one million tokens are known. Keep the same prompts fixed through
complete training documents crossing 1 and 10 million tokens, then all of
WikiText. Independently apply the same rules to PG-19, adding 100 million and 1
billion before its full run. Use the existing PG-19
[overlap screen](../../corpus/overlap.md) on both evaluation splits. Train
separately on each source.

1. Reproduce the WikiText test with both sides of its blanks. Apply the same
   deterministic blank selection to PG-19. Use a passage of two preceding
   paragraphs on both corpora. Compare Agreement to training alone and to
   Recurrence, Joint and Document. Use the same shuffled and unrelated controls.
   Document is the original strength-only comparison, preferring the document on
   ties. It beat Agreement on full WikiText dev open cuts, so report both across
   all tests.
2. Drop both right positions on the same blanks, still predicting internal
   alphabetic Masses. This pairs the trials. Eligibility reveals something about
   the next position.
3. Independently choose one cut per paragraph of six or more tokens. Pick a
   prefix length from one to the full length by hashing `open/{document}/{row}`
   modulo length, then adding one. Count any next Mass, including punctuation
   and an explicit paragraph end. End can be a target and cannot serve as an
   origin. Use the same training and document rules. Keep this history separate.
   Also report gains by type of target.

In each arm the earlier paragraphs remain visible with their chosen positions
permanently blank. Do not show the current answer or anything to its right in
prefix trials. Never cross paragraphs to align positions. Predict each trial
before updating history. The main endpoints are the change in top-choice credit
per trial and the change averaged equally across documents. Keep ties fractional
and abstentions in the denominator. Report document signs and sensitivity to
omitting any one document.

Separate these explanations after scoring.

- Did a visible triple containing the answer repeat? Could any visible triple
  have filled the slot before the answer was known? For one-sided trials only
  the left two origins can supply such a triple.
- Was the answer absent in training, visible earlier, or both?
- Did training abstain? Did the document rule rescue an abstention or change an
  existing prediction?

Compare against a direct implementation on small inputs before scoring tests.
Use the dev splits to debug. This is an extension on reused corpora. Keep all
outcomes including decreases. Repeated positions in one document do not supply
independent replications.
