# Comparing phrasings before looking at the answers

We used [the 320 earlier prompts](../names/questions.tsv) for development. A
fresh test has four prefixes for each subject. Two phrasings ask for the first
answer. Two ask for a different answer about that same subject. The test asks
how often changing the phrasing preserves the right answer **and** changing the
requested relationship changes it. The primary measure is subjects correct on
all four prefixes. Also report exact matches out of all prompt starts and on
both phrasings per relationship.

We specified the types of question and the wording. Four separate agents
selected subjects and checked answers against published sources apart from
Wikipedia. We know the patterns and topics in advance. We will record the
answers from both English Wikipedia snapshots before reading the answer files.
Structured is primary. The earlier encyclopedia overlaps with it substantially.
We will use the second run only to measure sensitivity to source coverage.

## Which rule will be tested?

Keep the subject selection from the
[named-subject study](../subjects/README.md). Retain maximal eligible names from
its introduction. Check additional rows containing that subject. Take one vote
per training row for each other eligible name within 24 positions of the subject
before crossing a stop. Keep up to 24 names with most votes and up to 24 with
most votes within five positions of a distinctive prompt Mass. Use the union,
never offering the reference to the predictor.

The **joint** rule counts distinctive prompt Masses in the opening positions of
a candidate's own introduction and within five places of the candidate in the
subject's introduction. For those matches we allow similar beginnings to a
spelling. Add one each for a mention of the subject in the candidate's
introduction, a placement after three or more final Masses from the prompt
somewhere in the training text and a particular observation repeated in at least
two other introductions. That observation requires the candidate and the subject
to be within five places of the **same occurrence** of a prompt Mass. Break ties
by the number of those other introductions, then by joint mentions, then by the
length of the observed prompt ending and the position evidence within the
subject article.

The choice among counts is exploratory on development. We compared two spelling
rules, three opening lengths, combinations of support from two introductions,
six counts of additional article support, several thresholds and tie priorities.
We chose this rule with 164 of 320 development hits and 70 of 160 successful
pairs. A rule that gives more preference to names found in the subject's
introduction and an extra point for five supporting introductions had one more
development hit and one fewer pair. The joint rule has fewer thresholds and we
prefer preserving both phrasings.

## Checks

Use the original [name completion](../names/run.py), simple co-occurrence, the
position in a single introduction, local and broader votes, direction controls
and rules omitting different pieces of the evidence. Count switches of the two
answers when the requested relationship changes. After opening the references,
check repeated material from development and whether the whole completed prompt
was present in the training introductions. Keep all subjects in the main counts.
