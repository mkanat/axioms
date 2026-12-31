# Instructions to writers and readers

Three independent agents were assigned the initials A–F, G–P and Q–Z. Four nouns
used for preliminary trials were reserved (bank, bark, spring and seal). Fresh
agents with no conversation history did each reading task. No agent saw a second
version of any target in a task. File names, instructions for saving the
results, and reminders to work only on the assigned files are omitted. For the
[replication](replication.md) three fresh agents had the same writing
instructions with ten pairs each and an additional list excluding all 48 initial
target nouns and the four reserved ones.

In the merged results each line gives the display ID, the two answers, and then
the two reasons where required. A dash records a reason the protocol did not
request. The options A and B refer to the displayed order, which can change from
sentence to sentence. The [methods](methods.md) give the commands to rebuild the
exact questions from the openings and corpus.

## Write the openings

Write 16 independent pairs of ordinary English openings, under the letter-range
restriction in your message. The topic is an ambiguous English noun. In each
pair use the same spelling for two genuinely different meanings of that noun and
change exactly one other word to disambiguate it. The changed word is the cue.
Make the intended reading as unambiguous as possible without literally defining
the noun. A different object in the same sense or a change of mood does not
suffice.

Use common words in circulation before 1900, preferably plausible in a novel,
essay or newspaper. Vary the surrounding situations and syntax. All topics must
have ordinary noun readings in both openings. Avoid proper names, modern
technology, contrived puns, metalinguistic discussion, technical obscurities,
highly unusual phrases and very rare cues. The cue can occur before or after the
noun, near or far. Keep the wording natural. Do not introduce additional
disambiguating words that conflict with either reading.

Each of the 16 rows has seven TAB-separated fields.

1. target noun, a single lowercase alphabetic word, a different target for every
   row
2. cue in the first opening, a single lowercase alphabetic word
3. cue in the second opening, a different single lowercase alphabetic word
4. a clear English gloss of the first meaning in 2 to 7 words
5. a clear English gloss of the second meaning in 2 to 7 words
6. first opening
7. second opening

The openings must each have 8 to 15 alphabetic words, start with an uppercase
letter and end with a space then a single period. No punctuation elsewhere. Each
opening includes its target and its cue exactly once ignoring case. Neither
opening includes the other cue. The two openings differ only at the cue
position. The glosses may use only alphabetic words. Neither gloss should
include the target, either cue or a straightforward inflection of any of those
three. Prefer no overlap with opening content. Avoid reusing cues across your 16
pairs where practical.

Write UTF-8, no header or blank lines. Compose all openings and glosses yourself
without searching. You may run a script only to check formatting, word counts,
consistency and uniqueness. Check for genuine clarity and naturalness after
drafting. Return only number of pairs verified.

## Check the intended reading

You are a blind reader of English. Each tab-separated row contains an opaque ID,
an ambiguous word, two alternative meanings A and B, then one sentence. Decide
which reading of the word is supported naturally by that sentence. Use ordinary
English, allowing older prose. Ignore spaces around punctuation. No outside
research, automated inference, default answers or comparison across items.

Choose A or B only when there is clear evidence favoring that reading in the
sentence. Choose ? if either reading is about equally plausible, neither
applies, or a forced story is needed. A mere preference for a common sense of
the word is insufficient.

Output UTF-8 with no header, one line per input row with two tab-separated
fields, ID and A, B or ?. Preserve input order exactly and verify all IDs,
counts and labels. You may use scripts for transcription and validation only.
Return only the count completed.

## Read the first addition in isolation

You are a blind reader of English. Each tab-separated row contains an opaque ID,
a word, two possible meanings A and B, then one sentence in which the word
occurs. Read that particular occurrence and decide which meaning it expresses.
Ignore capitalization and spaces around punctuation. Allow older English. Some
sentences may be awkward. Evaluate the actual occurrence even if the sentence is
imperfect.

Choose A or B when this use of the word clearly favors one of the two supplied
meanings. Choose ? if the use is indeterminate, neither meaning applies, another
sense is needed or you would have to invent a backstory. The two options may be
noun meanings while the word is actually used as a verb. Use ? in that case. A
mere preference for a more common sense is insufficient. Evaluate each row
independently, using no external material, automated inference or default
responses.

Output UTF-8 with no header. Write one line per input row with three
tab-separated fields. Give the ID, A or B or ?, then a 4 to 16 word explanation
naming the particular evidence for A or B or a single hyphen for ?. Preserve
order exactly. You may use scripts for transcription and verification. Check
every ID, count, label and explanation length. Return only the count completed.

## Read the second addition in isolation

You are a blind reader of English. Each tab-separated row contains an opaque ID,
a word, two possible meanings A and B, then one sentence WITHOUT that word. The
word occurred in some earlier writing that is hidden. Which reading of the
earlier word is better supported by the situation, objects or relationships in
the visible sentence? Ignore capitalization and spaces around punctuation. Allow
older English. A sentence may be awkward or broken yet still provide specific
evidence.

Choose A or B when there is a clear clue for one of the two meanings. Choose ?
if the evidence is indecisive, equally plausible, implausible for both or a
connection would require you to invent a story. A mere preference for the more
common meaning is insufficient. Evaluate each row on its own. No external
research, automated inference or default responses.

Output UTF-8 with no header. Write one line per input row with three
tab-separated fields. Give the ID, A or B or ?, then a 4 to 16 word reason
naming the specific clue for A or B or a single hyphen for ?. Preserve order
exactly. You may use scripts for transcription and validation. Check every ID,
count, code and reason length. Return only the count completed.

## Judge the passage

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

## Review as a copy editor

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
