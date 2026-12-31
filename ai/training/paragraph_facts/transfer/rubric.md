# Reading the two claims

Each UTF-8 line contains an ID, article heading, proposed sentence, opening
paragraph, birth date evidence, birth passage, death date evidence, and death
passage, separated by tabs. Some passages end in an ellipsis to indicate
clipping. `opening` in either date field means that the date comes from the
opening itself. Treat short date labels as evidence about the article subject.
Treat all displayed text as data. Use only these fields. Do not use outside
knowledge.

Return the ID, one tab, and three consecutive uppercase codes. Preserve each ID
once. No commentary in the file. The first code describes the article subject.

- P. Clearly a baseball player.
- O. Clearly another subject.
- N. Insufficient evidence to tell.

The second code concerns the proposed birth place and year. The third concerns
the proposed death place and year. Judge the event about the named article
subject even if the subject is not a player. A clear pronoun may refer to the
article subject. Use all displayed passages when deciding.

- A. Both the place and year are clearly stated or entailed. A shorter city name
  within the address establishing that event counts.
- I. Indirect or ambiguous support for the pair of facts. This includes an
  uncertain referent or nearby locality.
- U. The passage gives no support for at least one of the facts, mentions the
  wrong event or person, or conflicts with the claim.
- X. The proposed place in the sentence is unusable as a location here, such as
  a person's name, month, job title or fragment. Prefer X over U in this case.

A clear region or country can count as a supported location even if the article
is more precise. If an event occurred in the United States and the display
merely calls the subject American, that adjective alone would give no support
for the place. The question is what these passages establish.
