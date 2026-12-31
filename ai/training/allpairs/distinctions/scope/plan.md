# How much text is still the same observation?

Take the full source of one-token reference annotations used in the
[comparison](../plan.md). At which scope does the complete arrangement of Masses
surrounding a link suffice to distinguish its recorded destination? This is a
property of the finite source. It measures how many different observations a
representation can separate before anyone tries to use them.

Give every one-token link an origin and look only at the case-folded token
sequence. Begin with the Mass at the origin, then take one, two, four, eight,
sixteen, thirty-two and sixty-four neighbors on each side within the paragraph.
Retain distances and missing positions. Next take the entire anchored paragraph.
Finally take the entire anchored article body, retaining paragraph boundaries.
Exclude the title, source identity, other links and all outcomes from the
comparison. An arrangement includes the designated position. Exact equality is
checked on every character of the encoded records via token equality.

At each level count how many observations repeat, how often the same visible
input has distinct outcomes, and the minimum number of wrong answers if every
input must have a single destination. Count again restricted to classes shared
by at least two articles. Keep addresses for checking conflicting full-text
cases. Allow for editorial conventions and redirect titles when interpreting the
result. A destination is an annotation used to check the distinctions. It need
not be an independent Meaning. A single example of an input can always be
assigned its own recorded destination.
