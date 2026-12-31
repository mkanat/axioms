# When the description already occupies a position

The [first blind panel](../panel.md) exposed sequences such as
`is an a harbor pilot` and `is a the youngest of three sisters`. Its statement
writer always put a connector between the name and the **whole** description.
Sometimes the description already occupies one or more of those positions. Real
development descriptions seldom caused this effect. The new rule below changed
two of 63,830 real development answers and left the exact statement count
unchanged. It changed 74 of 152 in the original panel. The direct overlap
control changed only one. These are exploratory observations on the first panel.
Its original scores stand.

This follow-up fixes a second challenge after diagnosing that failure. Two new
independent authors provided [noun phrases](../prompts/names.tsv) and
[predicates](../prompts/predicates.tsv). Both provide 30 fictional names with
two ways of describing each. The compact form is an exact suffix of the expanded
form. In the noun set the expanded form adds an article. In the predicate set
the full predicate can follow the name immediately. The authors knew the
requested forms but had no corpus, prior examples or writer output. We verified
counts and the common endings before generating replies. These prompts
deliberately exercise the particular difficulty. They cannot measure its
prevalence.

## Fix the inference before looking at the new replies

Use the same training and elected `both` connector C as in the first study. As
in [the paper](../../../../symbols.md), vary one position while holding the
others fixed. Keep connectors from the broader search with the given name width
and final Mass, supported by at least three distinct first words in the training
descriptions. The modal connector width is two.

- **Prior.** Use the whole elected connector.
- **Same.** If the beginning of the description equals a suffix of C, take the
  longest such agreement and remove the corresponding suffix from C. Leave at
  least one description word after the agreement.
- **Occupied.** Starting at C, allow each observed alternative that differs in
  one position. Repeat until no new same-width connector enters the family. Let
  D begin with X, also leaving at least one word. Try preserving a prefix B of
  C. Require that `B X` is itself an observed connector and begins at least one
  member of the family. It can equal that member. Prefer longer X, then more
  training observations among the family members beginning with `B X`, then
  longer B, then the earlier observation of `B X`. Use B alone between the name
  and D. If no X works, keep C.

The [implementation](learn.py) has no list of grammatical words. The final rule
lets an alternative occupy a position even when the original election chose a
different word. An extra diagnostic on the real articles requires `B X` to equal
a family member, omitting shortening. We never consult the paired alternative
when answering a request. The [writer](surfaces.py) orders the two forms
independently by a digest of the key and uses distinct requests.

## Outcomes

Use the [same rubric](../rubric.md), controls and strict joint success as
before. Give each distinct display to one reader in each of two new groups of
six agents. Never give two responses for the same name to a single agent.
Readers see only their packet and rubric. Keep all 120 requests and report
failures and disagreement. Check packet hashes and record anonymized ratings.
The principal comparison is success among **60 expanded forms**, occupied versus
prior and same on identical questions. Report counts on compact forms as well.
Also ask how often the two outputs for one title agree exactly and both pass,
how often the compact response already includes the winning expanded form before
seeing it, and how many of the proposed name plus predicate statements simply
use the full input with a closing Mass. For the compact comparison require the
extra article to occur immediately before the compact words for noun phrases, or
the entire extra prefix to be exactly recovered for predicates. Count the two
author sets separately.

A complete response with the entire predicate supplied may require no
intervening words. Preserving those words in their right positions is the test.
The compact request is necessary to ask which ones can be inferred when omitted.
