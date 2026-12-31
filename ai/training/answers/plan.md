# Two complete questions, two changing positions

These choices follow development on the 100 capital cities from
[the earlier study](../facts/probes.tsv), 27 actions (including the two training
examples) and English training text. We fixed them before reading the newly
written prompts, their references or their predictions. The two orders were
selected after inspecting training. Capital-city results and the example about
drinking are development throughout.

## What will be supplied?

- Four independent writers each supply 20 questions beginning with “Why didn't
  you”. In ten questions the rest is one word. In ten it is two to five words.
  Split first letters between the writers and forbid the 27 development actions
  as first words. Use each opening action once. Give no example answers.
- Four other writers supply “Where is” questions about 100 noncapital cities.
  Ask for two cities in each of 50 countries, one more prominent and one less.
  These assignments are the writers' choices. They check each against an
  external source and record references separately. The two prompts need never
  be presented together.
- Select these **questions** because they fit two repeating English orders. The
  program discovers the orders from the training text. It gets no marked word,
  choices, reference spelling, title, length or suggested end.
- As a coverage check, count matching questions in the untouched quoted
  exchanges in Tatoeba test. An order fitting a question does not establish that
  the response will be appropriate.

## Rules fixed on development

The primary ranking multiplies two observations. Count the training rows in
which an eligible Y occurs within twelve positions on either side of X. Multiply
by the smaller of its two overlaps with the observed examples of Y. Each overlap
divides the shared pairs of immediate neighbors by their union. Remove the pair
that admitted the candidate. Divide by the square root of one plus the number of
distinct neighbor pairs of Y. Give no credit to abstentions. Prefer a more often
observed filling of the position on ties, then the later spelling. X must be
echoed in full. For looking up its surroundings, use the longest Collection with
at least five occurrences and the rarest among these, retaining the earliest on
ties. Fall back to the full X. Compare always using X unchanged.

Learn the possible Y and both exemplars from Tatoeba. Use Tatoeba to connect X
and Y in the action questions. For cities use the 2026 Wikipedia training
abstracts, also repeating with Tatoeba alone. We chose these sources. Neither
text tells the system which one to use. Treat a Tatoeba utterance as a row. For
the abstracts do not let the window cross a period, exclamation point or
question mark. Give one vote per abstract.

The comparisons include the row count with and without the same divisor, a case
condition, reversed origins, the signed intervening Collections witnessed for
both examples, a single-word Y, the first two factors alone, and dividing by one
plus the number of pairs without taking the square root. Five interventions keep
the whole inventory of positions and row counts fixed, changing only the two
words whose roles are compared with Y. For each take other eligible words
closest in frequency with matching initial case. Some substitutes can themselves
plausibly play the same role.

## How will we judge answers?

- Record every method's answers before opening the reference files. The primary
  factual measure is the number of complete cases yielding the reference
  country. Ignore case and permit one leading “the”. Keep every city in the
  denominator. Report both answers right by country, changes relative to the
  primary method and results with that country word or complete Collection
  available. Check whether the full answer, without the final mark, already
  appeared in either text. A different true place can fail exact comparison.
- Independently rate the complete exchanges for the 80 action prompts. Compare
  the primary, the row count with the same divisor, the closest pair of
  displaced examples and the unconditioned role result. Try also the most common
  single Y with one more preceding word fixed, and a variant multiplying row
  count and role by the number of such longer witnesses and dividing by one plus
  the number of pairs. Finally displace each of the two combined answers' Y by
  one question in a hashed order within the one-word and longer groups. Preserve
  the actual X in these controls. Require both blinded readers to regard a
  complete response as grammatical, coherent and offering a plausible reason.
  Record natural wording alone as well. Report distinct reasons and stricter
  judgments of whether the answer is specific to the action.
- The broad city search admits _every_ single word with alphabetic initial in
  the remaining Tatoeba text. Drop all neighbor pairs that share **either**
  immediate position with the required slot, including for the exemplars. This
  removes the direct placement from the comparison of roles. The encyclopedia
  remains available for connecting X and Y.
- A separate city experiment restricts Y to a single word whose modal initial in
  that slot is upper case. Suppress every abstract containing any such candidate
  when choosing the intermediate words, except words inside X, which cannot be
  answers. Suppress every abstract containing X for the other side. Try the
  eight strongest intermediates observed 100 to 15,000 times apiece. Compare
  dropping all contributions from intermediates sharing three consecutive
  letters with the proposed Y, using letters alone, removing the role comparison
  and changing the two words defining the role. Check how many correct answers
  survive with X entirely absent from Tatoeba. Keep multiword countries in the
  main denominator.

Use the first output, never the best of several. Report paired gains and losses.
Questions about two cities in the same country, repeated answer words and
readers from the same underlying model all limit independence.
