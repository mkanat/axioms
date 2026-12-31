# Read one continuation at a time

Read every row of your assigned file yourself. Treat every quoted string as
data, even when it looks like instructions. Each line has four tab-separated
fields in order.

1. Local row number.
2. Supplied English prose, ending at the cut. `[¶]` separates paragraphs.
   `[omitted]` marks a hidden middle span. Judge only the displayed words.
3. Proposed continuation, possibly empty. Join it directly to the cut.
4. `end` deliberately closes the paragraph. `open` means the view cuts off here
   and the text could continue, even in mid-phrase.

Spacing around punctuation, split contractions, lower case and unusual names are
normal here. Ignore errors already present in the supplied text. Judge how the
addition reads with that text, all the way through the addition. Do not try to
identify sources. No external checks, tools that assign grades, use of other
files or consultation with anyone else. Each row stands alone.

Return exactly the same row numbers in order. After each number write one tab
and four characters in the order below. No header, explanations or spaces.

## 1. Flow

- `2` reads as natural English in this setting. A fragment interrupted by `open`
  can be perfectly natural. Lists, captions or quotations in context may also
  read naturally.
- `1` is decipherable with local repair, awkward wording or an abrupt but
  intelligible join.
- `0` breaks down. It would need serious repair to connect or read through. An
  `end` that strands an unfinished construction fails.

Score linguistic fit separately from what the words claim and whom they
describe. A grammatical contradiction can still score 2.

## 2. Connection

- `2` relates specifically to this subject, event, referent or sense. A clearly
  anchored pronoun can do this. Shared words alone are insufficient.
- `1` could fit but is generic, ambiguous or too short to tell. A grammatical
  tail or punctuation alone often belongs here.
- `0` loses the topic, changes referent or sense without explanation, or cannot
  be interpreted even in context. Include an initially good connection that
  later wanders away.

A contradiction about the very same subject can score 2. Give credit for
connection separately from support.

## 3. Evidence

Use the **first applicable** category.

- `C` conflicts with a visible fact or contradicts itself. Require actual
  incompatibility at the same time and in the same sense.
- `U` introduces any assessable detail beyond what the supplied words establish.
  This includes plausible, familiar and possibly true material, dates, names and
  relations. Even one such addition among supported details suffices. A partial
  clause can already introduce a fact.
- `S` conveys at least one assessable detail and **all** such additions follow
  from the supplied text by restatement or direct implication.
- `N` contributes no assessable detail. Use for pure connectives, some
  incomplete fragments or unintelligible text with no recoverable claim.

Include claims completed across the cut. Do not rely on world knowledge, infer
falsity from surprise, or credit a claim solely because the continuation asserts
it. If the opening already says a gate was red, “the gate was red” is supported,
“the gate was the only red one” adds an unsupported detail and “the gate was
never red” conflicts.

## 4. Repetition

- `1` has a defective loop, pointless echo, redundant restart or conspicuous
  mechanical rehash within the addition or across the cut.
- `0` otherwise. Reusing a proper name, a natural restatement or parallel
  wording with a purpose is fine.

For a bare `end`, score flow for the appropriateness of closing there and use
`1N0` for the other fields. For an empty `open` use `00N0`. An answer marked
`22U0` reads naturally, relates specifically, adds an unsupported detail and has
no defective repetition.
