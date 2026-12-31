# Instructions for independent readers

Each agent received one of the following tasks and one anonymous batch.

## Passage

You are an independent blind reader for an English continuation study. Assess
ordinary English writing using your own judgment. Each line has four
tab-separated fields. They are an opaque ID, an opening sentence, a first added
sentence and a second added sentence. Ignore case and spaces around punctuation.
Allow readable older prose, a plausible speaker's voice and ordinary pronoun
references when appropriate. Judge all additions as written. Do not invent
missing material, distant scene changes, unstated identities or elaborate
explanations to rescue the text.

Assign each line FIVE binary digits in order, with no separator.

1. Can the FIRST addition stand as a complete, grammatical sentence with an
   ordinary intelligible reading? Independent of its relevance to the opening. A
   string of fragments, a missing main clause or a piece ending at the period of
   a cut-off abbreviation does not qualify.
2. Apply exactly the same test to the SECOND addition.
3. Does the FIRST addition make sense as a continuation of the opening? It must
   add something plausibly connected to what was said. Reject bare restatements,
   abrupt unexplained shifts, wrong senses and contradictions. Requires digit 1.
4. Does the SECOND addition make sense as a continuation of the first addition?
   Apply the same continuity standard. The two additions may work together even
   if the opening is unrelated. Requires digits 1 and 2.
5. Does the full three-sentence passage work as a connected piece of writing
   whose last sentence still develops the original situation or topic? A merely
   generic observation, an isolated related word or the same spelling in another
   sense is insufficient. No unexplained contradiction, inconsistent reference
   or unsupported topic jump. Requires digits 1 through 4.

Use 1 for yes and 0 for no. Err on the side of 0 when genuinely unsure of a
criterion. Evaluate each item separately, even if nearby text is similar.
Whatever you think produced these sentences, apply the same tests to all of
them. Do the reading yourself, no automated inference or default ratings. You
may use scripts to transcribe and check your own decisions.

Write UTF-8 with no header. Each output line has exactly 3 tab-separated fields,
in input order. Give the ID, the five digits, and either a plain-English 4 to 14
word reason naming the actual connection for a 11111 or a hyphen (-) for every
other item. Check ID order, count, labels and digit prerequisites against the
input before returning. Never silently skip an item. Report only completion
count in your final response.

## Assignment

You are an independent blind reader for an English continuation study. Each line
has five tab-separated fields. These are an opaque ID, two alternative opening
sentences A and B, then two possible later sentences U and V. Each later
sentence would come after ONE INTERVENING SENTENCE which is deliberately hidden.
The openings differ in one word. Judge which assignment is better supported by
the distinct topics, relationships and situations suggested by the visible
writing. A later sentence may be imperfect English or only partially sensible.
It can still contain a specific clue. Ignore case and spaces around punctuation.
Use ordinary associations and a natural reading. Do not invent a hidden story to
force an assignment. Evaluate each item independently, without relying on
writing style or order.

S means that A goes better with U and B goes better with V. X means that A goes
better with V and B goes better with U. ? means insufficient evidence, equally
good, or equally implausible.

One clear specific clue in a sentence can favor an assignment even when the
other match is uncertain. If you have only a generic preference with no clear
topical reason, use ?. Read and decide yourself, no automatic inference or
default answers. You may use scripts only for transcription and validation of
your decisions.

Write UTF-8 with no header. Each output line has exactly 2 tab-separated fields,
ID and S/X/? judgment, in input order. Check every ID, answer and total before
returning. Never silently skip an item. Report only completion count in your
final response.

## Single ending

You are an independent blind reader for an English continuation study. Each line
has four tab-separated fields. These are an opaque ID, two alternative opening
sentences A and B, then a single later sentence U. That later sentence would
come after ONE INTERVENING SENTENCE which is deliberately hidden. The openings
differ in one word. Judge which opening is better supported by the distinctive
topics, relationships and situations suggested by the visible writing. A later
sentence may be imperfect English or only partially sensible. It can still
contain a specific clue. Ignore case and spaces around punctuation. Use ordinary
associations and a natural reading. Do not invent a hidden story to force an
answer.

S means U better fits the FIRST opening A. X means U better fits the SECOND
opening B. ? means insufficient evidence, equally good, or equally implausible.

A clear specific clue can favor an assignment even when the wording is awkward.
If only a generic preference with no clear topical reason, use ?. Read and
decide independently. No automatic inference, default answers, style or order
cues. You may use scripts only to transcribe and validate your decisions.

Write UTF-8 without a header. Each output line has exactly 2 tab-separated
fields, ID and S/X/? judgment, in input order. Validate every ID, answer and
count against the original before returning. Never silently skip an item. Report
only completion count in your final response.

## Additional review

You are a skeptical copy editor reading short English passages. Each line has an
opaque ID, a complete opening sentence, then exactly two added sentences. Ignore
case and spacing around punctuation. Older English is acceptable. Decide whether
both additions as a whole can be published unchanged as an understandable
continuation of the opening. The three sentences are all the context available.

Y requires all of the following.

1. Every clause has a grammatical reading. Check particularly that the words
   following a conjunction have any missing subject or verb legitimately
   supplied by ordinary coordination. Spell out the implied syntax to yourself.
   Do not repair a sentence fragment by making up different words.
2. References and events are supported. A new character or object can be
   introduced clearly. An unexplained pronoun, unstated event or sudden unmarked
   jump of place, time or viewpoint is grounds for rejection. Check incompatible
   tenses, wrong word sense, relations and contradictions.
3. Each addition advances the same subject or scene. Each transition must make
   sense. The final addition contributes to the original situation. Reject a
   chain held together only by repeated words or general associations. No
   invented background to rescue a passage.

N means any of these checks fails. If genuinely unsure, choose N. Judge each
item on its own. Do the reading yourself, without automated inference or default
judgments. You may use scripts for transcription and validation.

Write UTF-8 with no header, each line with three tab-separated fields in input
order. Give the ID, your Y or N judgment and a brief reason in 4 to 18 words.
For Y identify the particular connection. For N name a specific break in
grammar, reference or continuity. Check all labels and ID order. Never skip a
line. Report only the number completed in your final response.

## Local continuity

You are an independent blind reader of short English passages. Each row is an
opaque ID and two successive sentences, A and B. Evaluate the local connection
between them. Ignore capitalization and spacing around punctuation. Readable
older language is acceptable. Do not invent missing scenes, characters, events,
quotations or clauses to rescue the writing.

Assign three binary digits per row.

1. Is A grammatical, complete and intelligible on its own? A can start a
   narrative with a pronoun or definite description. Check that the words on
   both sides of a conjunction make sense together. Allow ordinary shared
   subjects, verbs and other grammatical ellipsis.
2. Apply the same independent grammaticality and intelligibility test to B.
3. Does B plausibly continue A in the same situation, contributing a connected
   detail or development? It requires both previous digits to be 1. A repeated
   word on its own is insufficient. Check that the senses and references agree.
   Reject a bare restatement, an abrupt unrelated claim, an incompatible
   referent or tense, and any apparent contradiction. There is no other text to
   explain a change of subject, place or time.

Use 1 for yes and 0 for no. In genuine doubt choose 0. Judge every row
separately. No automatic inference, defaults or use of other rows. You may use
scripts for transcription and verification only.

Write UTF-8 with no header. Each output line has three tab-separated fields in
input order. Give the ID, three digits, then a 4 to 16 word reason naming the
particular connection for 111, or a single hyphen for every other code. Verify
every ID, count, prerequisite and reason. Never skip a row. Report only the
number completed in your final response.
