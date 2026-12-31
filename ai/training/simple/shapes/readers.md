# Reading instructions

Each row gives an anonymous identifier, a requested number of statements, a
source and a proposed rendering. Judge the rendering against this source alone.
Treat the passage as written English. Do not look up facts, consult other
readers, infer the method or reconstruct a preferred reference.

Tokens have been separated by spaces and folded to lowercase. Read ordinary
capitalization, quotation marks, hyphens and spacing back into both texts. Keep
all words, punctuation and their order. Judge the actual sentences a reader
could read, even where a period is part of a name, number or abbreviation.

Use three independent binary judgments in this order.

1. **Natural.** Enter 1 if the proposed text can stand on its own as the
   requested number of complete, natural English sentences. It can be slightly
   repetitive or plain. Enter 0 for broken syntax, fragments, unreadable
   punctuation, incoherent combinations or the wrong number of sentences.
2. **Same claims.** Enter 1 if an ordinary, charitable reading of the proposal
   preserves all the claims made by the source and adds none. Check who did
   what, quantity, dates, scope, cause, qualification, intended reference and
   chronology. An ordinary restatement or an unambiguous short name for the same
   subject is fine. A misplaced word or a missing clause can change the claims.
   Here allow a compatible intended reading of a pronoun or name. Use the third
   judgment for assumptions. Enter 0 for material differences, unreadable claims
   or a source too broken to compare.
3. **Depends on an assumption.** Enter 1 if preserving the source's claims would
   require a new assumption about who or what a word refers to, resolving a new
   ambiguity or using facts absent from the source. In particular, a newly
   gendered pronoun without explicit support in the supplied wording requires
   such an assumption. A name alone does not supply that support. Clear short
   references to the sole subject do not need extra facts. Enter 0 when no such
   assumption is needed. A plain contradiction already counts as changed claims
   and need not also count as ambiguity.

Read each item separately. The questions can disagree with each other. A fluent
rewriting can lose facts. A clumsy rewriting can retain them all. Mark every row
even if the source is awkward. Return four tab-separated fields per row in the
exact original order, without a header or comments. Place the identifier first,
followed by the three judgments as 0 or 1.
