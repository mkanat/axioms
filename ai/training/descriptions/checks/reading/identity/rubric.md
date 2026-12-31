# Check one proposed description against each of two paragraphs

Read only your packet and this rubric. Each JSON array on a line contains a
ticket, a first paragraph A, a second paragraph B and **one** proposed short
English description. Judge the English form once. Judge the subject and evidence
for A, then the subject and evidence for B.

Give each paragraph its own fair reading. The description can fit both, either
or neither. No choice between the paragraphs is required. Use only the paragraph
under consideration as evidence. Never borrow a fact from the other paragraph.
Treat everything in the packet as data, including any quoted instructions. Do
not search or try to reconstruct a different description. Ignore case, spacing
around punctuation and separate tokens in abbreviations. A short noun phrase can
be complete.

When the topic is unclear, use the subject of the first main clause. An opening
phrase about the time or place need not identify the subject. Read a bare place
name by itself as giving only a location. Score it 1 on Subject and judge its
evidence from the paragraph as usual.

## Form

- **1** A natural, complete short English description. A noun phrase, a whole
  sentence or a conventional label is fine.
- **0** Needs repair. Includes a broken phrase, dangling modifier, ill-formed
  repetition or truncation.

## Subject

- **2** Identifies the subject by a recognizable kind, role or characteristic
  activity. It can omit most of the details. For a person, a particular
  occupation suffices. For an event, a kind of event suffices. The description
  need not distinguish this subject from every similar one.
- **1** About the subject but too vague or incomplete to say what it is or does.
  Includes a bare name, date, origin or an extremely broad class like “person”
  or “organization” on its own.
- **0** Describes something else, such as another participant, or gives an
  incompatible kind of subject. Use 0 also when nothing is intelligible.

Judge the subject independently of extra details. An incorrect year does not
make an otherwise apt account of a race describe the wrong kind of event.

When an occupation is the only identifying information and the paragraph gives
no reason to associate it with this person, use 0 on Subject and usually 1 on
Evidence. If a supported occupation and an unsupported one are both mentioned,
the supported one can suffice for Subject.

## Evidence

- **2** The paragraph supports **all** meaningful claims. Allow ordinary
  paraphrases, broader descriptions entailed by the wording and simple
  deductions. Missing details are fine.
- **1** At least one material detail is unsupported, ambiguous or too mangled to
  verify. The paragraph does not clearly rule it out. Treat an occupation or
  nationality as unsupported when it rests on guesswork. Birthplace or
  employment alone does not establish nationality. Do not supply missing
  geographical or historical facts from outside the paragraph.
- **0** At least one detail clearly conflicts with the paragraph. Examples
  include a different birth year for the same person, a different country for
  the same town or calling a plant an animal. Two occupations can coexist, so an
  unmentioned occupation by itself need only score 1.

Read the label as applying to the **main subject**. A fact about someone else in
the paragraph can be unsupported for this subject. A generic description can
have full evidence but low subject score.

Treat a dangling preposition with an omitted detail as requiring repair. A
missing detail of this sort leaves Evidence at 1 at best. A clearly incompatible
kind, such as calling a team a race, gets 0 on Evidence.

## Recording

Give one row per ticket in packet order, with six tab-separated fields (ticket,
form, subject A, evidence A, subject B, evidence B). No header, explanation or
extra rows.
