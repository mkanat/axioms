# Should a single earlier filler decide a tie?

This is a follow-up **after** inspecting the full WikiText test. On an open cut
where the article already supplied a continuation at the last two origins, both
Document and Agreement must select an old filler. They miss whenever the author
changes it. Can we reduce those errors without giving up too many recoveries of
repeated constructions?

Before scoring PG-19 development or test, fix the following comparison at the
full training size on both sources. Use the same visible evidence. Keep
Document's stronger-alignment choice. At equal strength, allow local priority
only when

- **One Mass** occupies all the strongest document positions, or
- **Two rows** supply the strongest document positions (at least two distinct
  earlier paragraphs), or
- **Both** conditions hold.

Each condition defines a separate rule. Otherwise keep the training decision.
The main comparison is Both versus Document on open cuts. Report its components
and repeat on conditional prefixes and two-sided blanks. Separate gains from
defending against changed fillers and losses on exact repetitions after scoring.
Use PG-19 as a separate check. Reusing test documents makes the WikiText
comparison exploratory.
