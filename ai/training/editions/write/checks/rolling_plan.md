# Following the writer after an error

This is a separate descriptive check. We had already seen the aggregate restart
scores and checked a sample of whole generated endings. Before the all-row test
run we fixed the following procedure and its code.

Use American Standard as source and the paired Berean Standard training rows as
the other rendering. Take every source with an empty opening and every source
with six initial target positions whenever six exist. Include short endings and
the case in which only End is required.

Have [the independent writer](live.cpp) generate to End, using Each and Units
from the [restart comparison](restart_plan.md). Start again after every position
or after finishing the current Collection, respectively. The full generated text
remains visible, including errors. Cap each run at six times the source length
including End. The uninterrupted Strong writer advances its source cursor on
every exchange. Realigning from scratch can revisit earlier positions. Passing
the cap without End would therefore be informative.

Compare lengths, exact recovery and stopping against ordinary Strong and the
whole target ending. Exclude End when reporting lengths. Include it for exact
recovery. Verify every applicable six-position score and each whole score
against the independent adjacent-request calculation.

Check the end of the new text for at least three adjacent copies of one
Collection spanning at least twelve positions in all. Use the shortest period
that qualifies. Report separately how often this repeated sequence occurs in
neither the source nor the full reference. Twelve positions allow comparison
across two of the study's ordinary six-position windows. This detects a form of
repetition. It cannot prove that a run would continue forever.
