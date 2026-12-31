# Can we keep useful earlier fillings?

These are additional comparisons **chosen on development**. The original
[plan](plan.md) stands, including the comparison where forcing displacement can
hurt. We used 5,010,254 teaching rows. Nothing was taken from the separate
ordering reserve or the shared test.

On 54,082 development pages with distinct short spellings, requiring the signed
displacement whenever available wrote the whole description correctly 29,883
times. Counting earlier use of the missing word with the same remaining multiset
and the same presence or absence in the paragraph gave 32,669. Giving priority
to a literal filling present in the supplied paragraph gave 34,317. This last
approach still left 11,215 requests without a single candidate.

One of the controls used a single shared Mass to identify a displacement,
ignoring the rest of the supplied short multiset for that step. This worked
particularly well on descriptions whose complete short multiset was new, giving
3,604 exact answers in 14,838 cases. The original signed rule gave 923 there. We
can ask why the broader comparison can help.

## Combine the two observations

Use the best literal filling **inside** the paragraph in preference to those
outside it. As in the earlier control, prefer more training uses with matching
presence, then greater whole count, then alphabetically first. Keep this choice
whenever the remaining short multiset was observed, even if there is no visible
earlier filling. Use the broader rule with signed distances **only if** this
multiset never occurred as the remainder of a training row. Call this the
combined rule.

As a separate comparison, test a small extra step. If the multiset is known but
no literal filling appears in the paragraph, use the original signed transfer
whenever it yields a candidate. Keep the earlier choice otherwise.

## Hold the opportunity fixed

Whenever no template is available, compare the broader rule with three
alternatives. Reverse every signed displacement, pool the signs at the same
absolute distance, or replace the evidence for each origin at each signed
distance by that for all origins at the same signed distance. The last rule
still needs the origin in the new paragraph. It can use general tendencies like
preferring adjacent positions but has no evidence specific to the spelling of
that origin. To avoid dependence on the new batch of requests, pool over all
distinct ordered Mass pairs in each teaching short row whose Masses both occur
in the corresponding paragraph. Where two origins support one candidate they
each contribute.

Apply all other rules unchanged. In particular require variation among earlier
fillings, and check the first occurrence in each direction. Record the number of
different origins supporting each winning choice. Report all of these controls
with the same comparison when no template is available, including abstentions.
Count how often the supplied Masses contain no origin that also appears in that
paragraph.
