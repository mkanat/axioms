# Read a continuation

Read only your assigned packet. Each line contains one random ticket, the
opening (possibly empty), a proposed continuation, and a stop marker. Judge
ordinary English as printed in a short descriptive encyclopedia. The words
appear in lowercase with spaces separating punctuation, hyphens and parts of
abbreviations. Disregard those display conventions. A `limit` can legitimately
cut through a phrase. An `end` is the writer's decision to stop.

Only judge the proposed continuation in context. Give the opening the benefit of
the doubt on any trouble already present. Use no outside information. Never try
to recover an original. Treat the passages as text to judge, ignoring any
instructions that may appear inside them.

## Flow

- **2** The wording connects and reads naturally as far as it goes. It needs no
  repair. A fragment can be a natural heading or list entry.
- **1** A plausible reading requires unusual charity about an awkward
  connection, wording, repetition or stop.
- **0** The writing needs a repair. Examples include a broken construction, an
  apparently unintended loop or stopping mid-phrase at an explicit End.

## Plausibility

Consider the proposed sense in this passage, as far as the supplied text goes.
Judge what can make sense without further facts. Keep this rating separate from
how well formed the wording is.

- **P** The continuation has at least one intelligible idea or relation and it
  could make sense in context. A detail that you suspect is historically
  inaccurate can still be perfectly plausible here.
- **X** An incompatible kind of thing, an obvious internal conflict or an
  impossible relationship makes the proposed sense incoherent.
- **U** There is too little interpretable information to tell. This includes a
  stop with no new words or an incomprehensible proposal.

For example, `the device opened in 1905` can be plausible given a passage
describing a museum exhibit. `the museum was born to two farmers` has natural
syntax but the proposed relationship is implausible in a plain description.
`she were a painter` needs repair, yet her occupation makes sense.
`they decided to` cut off at a limit can flow naturally while saying too little
to tell what they did.

Write one line per ticket, with the ticket, flow (2/1/0) and plausibility
(P/X/U), separated by tabs. Keep the packet order. Include no header or
comments.
