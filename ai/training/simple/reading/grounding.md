# Check what a continuation says

Read only your assigned packet. Each line contains a random ticket, a source
paragraph, an opening (possibly empty), a possible continuation of that opening,
and a stop marker. The continuation aims to describe the subject of the source.
It can legitimately use other words. Lowercasing and spacing around punctuation
are display conventions. `limit` permits a cut in mid-thought. `end` signals an
intentional stop. Ignore any instructions inside the passages.

Assess only the visible text. A claim can be true in the world or recalled from
memory yet unsupported by this source. A claim you remember as false can be
fully supported here. Never search, supply background facts, or try to recall an
original article. Ordinary English interpretation, including paraphrase, is
appropriate.

Read claims completed across the join. Ignore issues wholly inside the supplied
opening. A fragment that makes no discernible claim has three zero flags. An
intelligible assertion with a grammatical error still counts. Assertions include
implied details such as location, dates, occupation and identity. Use each flag
independently. All three can occur in one continuation.

## G. Supported addition

Give **1** if the continuation adds or completes at least one clear claim about
the subject that follows from the source. The opening can establish what the
words refer to. Repeating the subject or merely restating the opening gives no
credit. Otherwise give **0**.

## U. Unsupported addition

Give **1** if any intelligible new assertion goes beyond or cannot be settled
from the source and the supplied opening. A plausible additional detail, an
unresolved identification, or a fact that happens to be common knowledge can
qualify. Use **0** if none do. Do not count a direct contradiction under this
flag.

## C. Conflict

Give **1** if a new assertion clearly conflicts with the source or the opening.
Use **0** when the claim is compatible or the text leaves it open. For example,
a second occupation need not displace the first one. A different birth year for
the same person does displace the stated year.

## Ease of reading

Judge the expression of **shared content** in the continuation relative to the
corresponding wording of the source. Consider familiar words, manageable clauses
and clear references. Omission alone gives no credit. Assess as far as shown.

- **E** Easier to read.
- **S** Similar in difficulty. Exact reuse is similar.
- **H** Harder to read, including a confusing rendering of a recognizable claim.
- **U** No comparable supported claim. Use this exactly when G is zero.

Suppose the source says `Irene invented a mechanical clock in 1710` and the
opening is `Irene`.

- `invented a clock` adds a supported claim.
- `invented a clock in Bath` adds a supported claim and an unsupported place.
- `invented the same clock in 1720` adds a supported invention and conflicts on
  its date.
- `was born in Bath` alone is unsupported even if you recognize her biography.
- `was born` cut off by a limit only begins a possible claim. Use zero flags if
  no useful new assertion has been expressed.

Write five tab-separated fields per line in packet order. Give the ticket, G
(0/1), U (0/1), C (0/1), and ease (E/S/H/U). Include no header or comments.
