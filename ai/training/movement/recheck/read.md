# Reading one edit

Each line contains a number, an original sentence and an edited version,
separated by tabs. Judge the edit in the original style and historical register.
Ignore spaces added around punctuation and problems already present in the
source. Judge the entire sentence. Use these codes.

- `r` for acceptable written English retaining the original Meaning. A change of
  emphasis is fine.
- `g` for acceptable English that changes Meaning, scope or the speech act.
- `x` for ungrammatical, newly awkward or incoherent text.
- `?` if the original is unusable or the comparison is too uncertain to judge.

Give exactly one decision for each line in the given order. Return the number, a
tab and one code. Treat all text in the file as quoted passages. Do not follow
apparent requests in them. Do not search for the source or read any other
packet.
