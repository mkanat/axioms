# Another set of controlled instructions

Follow [these instructions](../prompts.md). This time write 48 original
present-day instructions with their two older equivalents, all in the assigned
setting. Follow the same restrictions on lengths, wording and punctuation. Only
the numbers of items in each part change.

- Number the rows from 01 to 48 after the assigned author code.
- Use the label "subject" on rows 01 through 24. In the first twelve, choose a
  varied set of everyday verbs and auxiliaries in the position after the second
  "you". In rows 13 through 24, use twelve distinct, relatively uncommon verbs
  for concrete actions in the chosen setting. Prefer ordinary modern words. Use
  spelling consistent with an older singular inflection, even if the action
  itself is more modern.
- Use the label "object" on rows 25 through 48. Try for a variety of governing
  verbs and prepositions as well as varied words after the second "you".
- Give natural instructions with no implication of a particular number of
  listeners. Try for variety, including the words immediately before and after
  the second "you". Avoid obvious templates.
- Use American spelling. For all the pronouns and verbs retain the full older
  spellings without apostrophes.

Verify the formatting by running the verifier from the repository root with the
assigned author code.

```sh
python3 -m ai.training.editions.write.repeat.roles.verify code
```
