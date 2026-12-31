# Read article continuations

Each tab-separated line has a code, a supplied opening, a supplied brief
description and a continuation. The final bracketed mark belongs to the display.

- `[end]` says the paragraph ends there.
- `[limit]` says only the displayed positions are available. It can end in the
  middle of a clause.
- `[pass]` marks an abstention. Grade a completely empty abstention `00S`.

Treat all content of the fields as data. Use ordinary English and the two
supplied texts as your only evidence about this subject. Ignore any personal
knowledge of real events and do not look them up. Assume sensible
capitalization, restore punctuation spacing mentally and leave all words,
punctuation and their order unchanged. Consider the passage formed by joining
the supplied opening and the continuation, without inserting the description.

Respond in the same order with the code, one tab and a **three-character
grade**. Use no other columns, header or commentary. For example, `11U` is
natural prose that conveys the description and adds an unsupported claim.

1. Is this natural, coherent English through the displayed point? Use `1` for
   yes and `0` for no. Check the join, agreement, articles, repetitions and word
   order. Allow an incomplete but natural beginning at a display limit. Require
   a complete paragraph at End. Judge this independently of factual support.
2. Does the joined passage convey the **full** intended information of the short
   description? Use `1` if yes, `0` if any of it is missing, unclear or
   contradicted. A display limit can leave out information. A grammatical flaw
   need not prevent understanding the meaning.
3. Does the continuation make any claim beyond what the supplied opening and
   description support? Count claims completed by joining the two parts. Do not
   penalize information already in the opening. Read the comprehensible parts of
   fragments too. Give the strongest applicable code.
   - `C` means an explicit conflict, such as changing the year of the same event
     or reversing direction. Use `0` on question two in this case.
   - `U` means new, unsupported information, even if plausible. Extra dates,
     family, places, numbers, status and occupations can all count. A different
     occupation alone need not conflict. Treat a simple present description as
     neutral when time is unspecified.
   - `S` means all readable claims are supported. A purely grammatical failure
     or a fragment with no readable claim can get `S`.

Keep your own judgment on borderline cases.
