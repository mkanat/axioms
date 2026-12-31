# Are the removed words optional?

Consider a question the [program](support.md) can write.

- The original is **She never fixed the bronze gate.**
- The program writes **Did she never fix the bronze gate?**
- Omitting the restored word gives **Did she fix the bronze gate?**

Both questions have ordinary English form. The second asks the opposite
question. Temporarily removing a word to work out an arrangement says very
little about its contribution to the proposition.

## Separate reading test

Starting from the previous 2,240 prompts, take every case with exactly one
temporary removal where the prediction differed from the procedure without
removal. We saw the writing scores before designing this
[comparison](omission-plan.md). We did not restrict to successes.

| Output    | Permitted sites | Removed one or more | Removed exactly one | Changed prediction |
| --------- | --------------: | ------------------: | ------------------: | -----------------: |
| Question  |             562 |                 548 |                 531 |                365 |
| Statement |             323 |                 323 |                 317 |                 90 |

Twelve fresh AI readers [rated](reading.txt) the alternatives. Each row received
two judgments with separately mixed orders. The third proposal deletes just the
word returned to its site in the second proposal. Everything else stays fixed.
In the following table a case counts only when both readers accepted the
relevant property.

| Proposal                      | Question form / 365 | Also same proposition | Statement form / 90 | Also same proposition |
| ----------------------------- | ------------------: | --------------------: | ------------------: | --------------------: |
| Earlier, no temporary removal |                   8 |                     8 |                  46 |                    45 |
| Restore the word              |                 354 |               **339** |                  57 |                **56** |
| Omit the word                 |                 354 |                    55 |                  85 |                    52 |

The first row is low by design. These are exactly the rows with altered
proposals. Even on that selection, 49 questions and 28 statements worked both
ways, restored or omitted. On 247 questions both readers accepted the restored
proposal and judged the omitted version grammatical but changed in proposition.
They split on another 43. For statements the corresponding counts were 23 and
five. See the [joint counts](omission-scores.tsv),
[per-word table](omission-words.tsv) and [ratings](omission.tsv). In the score
file, `base`, `swap` and `origin` identify the three rows in order.

## The same movement has different consequences

| Output    | Word     | Cases | Accept restored | Accept omitted | Accept both |
| --------- | -------- | ----: | --------------: | -------------: | ----------: |
| Question  | never    |   109 |             108 |              0 |           0 |
| Question  | always   |    16 |              15 |              0 |           0 |
| Question  | still    |    21 |              13 |              2 |           2 |
| Question  | book     |    13 |              13 |              1 |           1 |
| Question  | really   |    16 |              15 |             12 |          11 |
| Statement | actually |    15 |              14 |             14 |          14 |
| Statement | ever     |    29 |               0 |             24 |           0 |

For `never`, even without that word both readers accepted the **form** in 108
cases. In those same 108 cases, they agreed that the omission lost the
proposition. With `book`, the opening used was `this` or `that`. A statement
about a book can be turned into a question about `this` without breaking the
grammar. Whether the referent remains the same is another matter. On some
inputs, keeping the proposition depends on what a reader assumes about the
situation.

The last row exposed a problem with the earlier **writing instructions**.
Writers were explicitly asked to keep `ever` or its equivalent unless outright
impossible. On these 29 changed outputs they agreed on a statement in 18 cases.
Fourteen of the program's statements matched exactly. Both new readers
independently judged all 29 restored forms ungrammatical. Omitting the word
worked for 24 of them.

All of these judgments come from a common model and the three sentences appeared
together. These are useful distinctions among the instructions, the generated
wording and the resulting judgment. They do not establish a universal rule for
`ever`. A [new test with plain movers](slots.md) asks whether earlier position
evidence can help decide when the word stays.
