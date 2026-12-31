# Evaluation plan for rephrasing

We chose these comparisons after inspecting development data, before proposing
or scoring test rewrites. This records our choices, without an independent time
stamp or registration.

Use Tatoeba English utterances and the connected-component split in
[the data guide](../corpus/tatoeba.md). Learn from unlinked training rows only.
Write answers for every test row before opening test references. No choices of
location, length, form, number of references or paired sentences as input.
Remove case differences, keep punctuation, and require an exact complete
sequence. If a rule abstains, include that source in the denominator. A source
ID may have multiple allowed answers. Do not score a link if both rows have the
same words after case folding and punctuation removal. Report direct English
links and, separately, links without a direct edge where at least two other
languages supply shared translations.

- The **primary exchange** uses full frames for discovery, compares the fraction
  of uses shared, protects interior capitals unless letters are conserved and
  permits placement at new endpoints (`free`). Compare counts, removing the
  capital check, retaining known endpoints, checking just the destination and
  reflecting the two endpoint positions. Report all eligible sources and the
  subset with a possible one-to-three-word exchange. For `free_other`, also
  require alphabetic tokens, no capitals by the interior test, no shared token
  and neither spelling contained in order in the other. Evaluate against the
  matching reference subset without filtering references on capitalization.
- Allow insertion or deletion of any learned interval, separately from the
  nonempty exchanges. Our **primary combined proposal** compares the free
  exchange against the most widespread optional interval at places with at least
  three witnessed optional uses (`dominant`). In development the most widespread
  was `that`. Also compare letting every optional form compete on local coverage
  (`either`). Starting with that version, revise twice, compare to freezing the
  second choice on original positions and test stopping when the second change
  covers less than a quarter. Report recovery on the references too wide or
  punctuated to be generated in a single step.
- Test transferring changes in spelling from at least two _other_ beginnings.
  Compare their mean coverage to their total shared frames and audit where the
  exact exchange never occurred in training.
- Repeat the main comparisons on the same questions, suppressing all training
  rows by CK and comparing with a sample of the original training data matched
  exactly for row counts at every length. Also check links with different
  owners. Do not use these runs to revise the rules.
- Independently sample rewrites for blind reading, using no link evidence.
  [The sampling code](review.py) fixes methods, sizes and priorities. Include
  utterances of four through 24 tokens. Deterministically sample by source ID
  digest, at most one item per component across the four groups. Take 80
  ordinary sources, 64 strong combined proposals, 64 strong proposals with no
  letter containment and 48 strong two-step revisions. Strong means coverage of
  at least one eighth, required for both steps in the last group. The cutoff was
  selected after inspecting the range of scores on development. Two independent
  readers use [the reading guide](reading.md). Score the lower of their two
  grades. The strong groups are deliberately selective.
