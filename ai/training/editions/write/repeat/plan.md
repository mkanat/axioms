# When a word returns

The [paper](../../../../symbols.md) distinguishes occurrences of the same Mass
by position and allows alignment relative to more than one origin. Consider a
word X which occurs twice in a passage. An earlier position suggests X became Y.
Can that observation supply another origin for a later position? How far can it
reach? The answer at the later position might be Y, X again, or a third word.

This is a follow-up after the main writing results. It reuses those passages.
John 14:15 in the test set suggested part of the design. Starting with BSB and
trying to write ASV, the ordinary writer made one "you" into "ye" and the next
into "thou shalt". In a trial before this plan, imposing the earlier "ye" as the
beginning of a new proposal gave "ye shall". The reference has "ye will". A
repeated word may support a useful change without yielding an exact match.

## Writing rules

Use the [primary Strong writer](../procedure.md) and its two rediscoveries of
origins. Include punctuation. For any lexical spelling X take just its first and
second occurrences in the source, provided there are two or more intervening
positions. Try **one** intervention at that second occurrence. If an earlier
proposal has consumed the position, keep the ordinary draft and score that local
attempt as a miss. If the method has no evidence it also keeps the ordinary
draft. With no opening, the prior X to Y must actually have been written by the
writer as a change of one lexical token to one lexical token. With an opening we
provide a position for it as described below.

1. **Base** is the ordinary completion all the way to End.
2. **Memory** uses training rows where the same earlier X has the same single
   substitution Y in the aligned first occurrence. In these rows start the
   ordinary vote at the second X using all the usual alternating position
   columns. The same separation rule applies in training. A second origin inside
   a longer training interval supplies no vote. We pool over all observed
   positive distances between the occurrences. Any supported Collection can win.
   Resume ordinary writing from the new positions.
3. **Repeated** uses those training occurrences but drops the requirement that
   the earlier substitution be Y in particular.
4. **Distance** also requires exact agreement with both signed offsets, from
   first X to second X and from the first Y to the current writing position.
   **Narrow** instead requires Memory to agree in at least as many local columns
   as Base. A literal fallback has zero columns.
5. **Carry** requires that the proposed second interval begin with Y. This gives
   the usual decision a one-word opening to match. It has to be supported by at
   least two eligible training occurrences with a unique winner. **Borrow** and
   **Frequent** substitute an unrelated earlier rendering of X, or the most
   frequent one. Use all one-token lexical changes of X in the training
   observations. Borrow uses a fixed digest of the source and its two positions
   to pick an occurrence. Ties in frequency go to first observation.
6. **Word** directly consumes one X and writes one Y, then resumes. **Patch**
   replaces just that token in the existing draft, thereby keeping all following
   words. Carry, Borrow, Frequent, Word and Patch leave a decision already
   beginning with their requested spelling alone.

Memory was chosen after seeing development results. This learns a restricted
table of positions relative to an actual earlier alignment. It uses no supplied
parts of speech, agreement rules or dictionary. Compare with Base and Repeated
first. Compare also with carrying the earlier spelling and revising only the
single word.

## Natural passages

Use every direction. A passage can give several requests, one per repeated
spelling. All alternatives for a request receive the identical earlier words.

- **Free** starts at the beginning with the complete source only. Verify every
  Base answer against the already issued main draft.
- **Early** looks for a shared pair of positions on either side of the first X.
  Require each pair to be unique in the source. Shorten at Start if necessary.
  Read the target from Start up to and including the first matching flanks
  enclosing a different lexical spelling Y. Give the writer that opening and
  resume from the position after the corresponding right flank in the source.
- **Near** continues supplying actual target words until the first match for the
  two positions immediately before the second X. Require that pair to be unique
  in the source. Begin writing at the second X. Treat the end of the opening
  itself as a known cut. The occurrence after the opening may still have a
  different role or occur elsewhere.

Measure **whole** exact replies, including End, for all such requests and all
interventions. For Near measure exact next token, next two, and next six after
the observed **opening** whenever that many real positions remain. This
comparison needs no assumption about whether another X will actually follow.
Give separate counts for an earlier Y more than six positions away, for these
distant cases with sixes absent from all six training editions, and for passages
clear of the [overlap screen](../../../corpus/editions/README.md).

For comparing positions across Free, Early and Near also measure the **located**
subset. After issuance, require the same unique two positions on both sides of
each source occurrence to enclose a single lexical word in the reference as
well. Require a change at the first word, and at least two intervening positions
in the reference. Account for Start and End like the
[reverse study](../reverse/plan.md). Check any supplied origins against that
location. These conditions select for copying the neighbors. Report the second
word alone, both first and second words right, and two and six consecutive
positions from the second. Use **the writer's own cursor** to read those last
three forecasts, even if the earlier text differs in length.

Separate cases where the same Y is needed again, X returns unchanged and a third
word is needed. Report earlier Y correct despite an otherwise wrong beginning,
including when the writer itself supplied Y. This is a descriptive selection on
earlier output. The complete output counts keep all the errors. Report paired
wins and losses for Memory against each method.

## Controlled passages

Four independent agent authors each supply 24 modern
[instructions and two older renderings](prompts.md). They receive the same task
with different settings and no results. Fix this plan and writing program before
inspecting their wording or testing them. Use BSB to ASV training. Supply the
initial "Thou" or "Ye" and two more positions (Early), or all the way up to the
second "you" (Near). Use the same [writer](carry.cpp) with the already known
source position. No role or intended verb appears as an extra label in any
request.

Grade both versions of **each pair** together on the word, on that word plus the
following one and on six positions. Also check both entire instructions through
End. Record reversed choices and the two one-sided outcomes. Near must have
identical Base continuations after the differing openings. Separate cases where
both Early drafts have already deviated before the repeat. For subjects, merely
repeating the first pronoun always gives the desired second pronoun. Check
whether the **verb** agrees as well. For objects the desired second forms are
**different** from those at the beginning.

Examine when at least one desired two-token form is absent anywhere in target
training, when at least one ordered triple of earlier pronoun and later two
tokens is absent, and when this triple is absent at the authored distance.
Record also when **both** six-position continuations are unseen across the
entire training collection. The controlled references deliberately isolate a
distinction and hold the rest of the wording unchanged. They are constructed
tests of the operations, outside the domain of the editions.

## Development observations

Of 1,928 Near openings, Base matched 1,062 next words, Repeated 1,096 and Memory
1,144, compared with Carry's 818. On 1,499 sixes the counts were 272, 291, 294
and 176. The located subset had 862 questions. Of these, 459 needed the same
spelling again. With a correct first change but a wrong opening written by Free,
Memory matched 186 of 216 second words and 60 of 137 sixes against Base's 178
and 55. These observations motivated the selected comparisons. The additional
natural test results are exploratory given the reuse of primary data.
