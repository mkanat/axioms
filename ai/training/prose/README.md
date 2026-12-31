# Continuing English prose

[Summary of all studies](../README.md) · [Try your own prompt](live/README.md) ·
[Inputs and file formats](files.md) ·
[Freshly written prompts](prompts/README.md) ·
[Reserved comparison](combined/README.md) · [Free continuations](free/README.md)

We give a writer a prefix. It sees no hidden words, number of words to go,
title, link target, subject label or heading. In some trials it can also read
earlier paragraphs in order. It can use words in the question that never
occurred in training.

Two comparisons answer different questions.

- **An independent prediction at every position.** The author supplies the
  complete opening each time. The [combined writer](combined/plan.md) can place
  one symbol, including End, or propose a Collection of up to six. It can
  succeed on an opening that it could never have written by itself.
- **Continue from one opening.** On a [sample of articles](free/plan.md) the
  writer now sees its own earlier decisions. It may stop, decline to write or
  continue through 36 positions. A separate
  [controlled study](prompts/README.md) tests usage outside the encyclopedic
  source.

On reserved articles the combined writer gained **120,678 exact sixes** over the
strong literal answer. After removing long training matches it still gained
107,566. The [longer comparison](combined/chains/test.md) found an advantage
over direct article evidence at twelve positions. On that same overlap screen it
lost at 36. [The independent drafts](free/README.md) include the words written
after an error.

## How each decision is made

[Training](../corpus/links/README.md) supplies 3,391,170,214 tokens in
48,642,388 paragraphs. The positions include punctuation. Within each paragraph
we can align on single Masses or longer Collections, in the sense of
[Similarity from Symbols](../../symbols.md). The rules for selecting and
settling conflicting proposals are experimental choices.

1. Find a long Collection ending at the current position. At its
   [other occurrences](literal/README.md), count either complete replies or
   occupants of the next position. Resolve ties using development choices. This
   gives a strong literal comparison. The simplest version, called One, permits
   a single witness at the longest match.
2. Ask whether [an earlier expression should recur](returns/plan.md) where a
   different expression recurs in another paragraph. Check evidence that it
   [can vary](returns/support/plan.md) and, separately, evidence for
   [keeping the original expression](returns/fixed/plan.md).
3. Ask where a [previous passage](history/README.md) in this very article
   supplies a longer agreement. Check separately for a
   [return to the first Collection](opening/README.md) of the article, for
   [other words at either side](partners/README.md) that can change together and
   for [observations of several positions together](joint/README.md).
4. The [priority rule](combined/plan.md#which-proposals-get-a-turn) takes the
   first qualifying change to One, retaining the strong literal choice in the
   absence of a change and protecting its immediate End. Other
   [experiments](combined/agreement/plan.md) require agreement between sources.
   This is a selection between complete replies.
5. To continue, append one or up to six positions. Align again on the enlarged
   paragraph. The writer's draft remains separate from the training
   observations. A [repetition check](free/echo/plan.md) asks whether the same
   phrase has ever recurred at this particular distance elsewhere.

## Check the results

The [overview](../README.md#can-we-continue-an-arbitrary-prompt) gives the
central numbers. In the tables, `next` counts correct first positions including
End. `six` requires six real tokens to come, all correct. `full` also allows a
shorter answer exactly through End. All rates use the corresponding eligible
denominator, including failures to write. Development articles were used for
design. The reserved partition has 71,432 articles, 491,081 paragraphs and
34,462,828 openings. Other studies have used these articles for different tasks.

| Question                                    | Read first                                                                                                                                                                                                                                                                         |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Which alternatives changed decisions?       | [Next](combined/tables/dev.next.panels.tsv) and [six](combined/tables/dev.six.panels.tsv) on development. Select `combined`, `literal`, `all` in the first three columns. The paired wins and losses compare exactly the same openings.                                            |
| Could the answer be copied?                 | The [exposure check](overlap/README.md) searches full paragraphs, runs of 32 positions and actual sixes. The [independent audit](combined/checks/README.md) also checks earlier paragraphs and the visible prefix.                                                                 |
| What if the writer has to keep going?       | [Counts](free/tables/dev.outcomes.tsv), [paired changes](free/tables/dev.pairs.tsv) and [independent replays](free/tables/dev.checked.tsv) on development. Use `random` and `all` for the equal-article sample. The move and dispute samples deliberately select unusual openings. |
| What happens after a correct first step?    | [Repeated placement from a true opening](combined/chains/development.md) keeps earlier decisions only while they agree with the original. Once a wrong position is written, only the free trial can show where it led.                                                             |
| Do the positions determine a unique answer? | [Observed paths](paths/README.md) and [exhaustive small collections](paths/matrix/worlds.md) distinguish a possible answer from one that is forced.                                                                                                                                |
| How much is still open?                     | The [study record](../checkpoint.md#prose-dependencies) lists the commands for each stage and the state of the larger [book](books/README.md) and [scale](scale/plan.md) comparisons.                                                                                              |
