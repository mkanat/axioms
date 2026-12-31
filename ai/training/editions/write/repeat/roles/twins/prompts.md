# Same words, different positions

Follow the [original rules](../../prompts.md) about five fields, controlled
wording, punctuation and lengths. This round consists of **12 pairs** of
instructions, 24 lines. All 24 are original modern-day requests. Within each
pair the second "you" must have exactly the **same immediately preceding word
and the same immediately following word**. Use ordinary alphabetic words there.
Do not repeat a complete instruction.

- Use the assigned author code and two digits from 01 to 12. For each number
  first write the subject line, adding an "s" to that key. Then write the object
  line, adding an "o" to the key. Use the labels "subject" and "object" in field
  two, as before.
- In each subject line, the second "you" is the subject of the very next
  present-tense verb. The singular older form of that verb must differ from the
  modern one. In its paired object line use that same modern verb immediately
  after the second "you", but ensure "you" is clearly the object of a
  preposition or verb. Leave the following verb unchanged in both older versions
  of the object line.
- Pairs 01 through 04 use "before" as the immediately preceding word. Pairs 05
  through 08 use "after". One can give an instruction to do something before or
  after the listener performs an action. A contrasting sentence could refer to a
  plural group placed before or after the listener. The plural group performs
  the action. Make the contrast clear and natural.
- Pairs 09 through 12 use an immediately preceding word that can function as
  either a noun or a verb. Choose from "watch", "help", "make", or "notice". In
  the subject line that word is a noun preceding a relative clause with the
  pronoun omitted. In the other line use the same preceding word as a verb
  taking an object followed by a bare infinitive. Use at least two of the four
  suggested preceding words. Change the wider topic as needed.
- Within the twelve pairs choose twelve different following verbs. Keep the
  contrasts varied and plausible. Ensure all 24 direct addresses are independent
  of the rest of the statement and could address a group or one person equally
  naturally. Use American spelling. Avoid ambiguous constructions.

Run the verifier from the repository root with the assigned author code.

```sh
python3 -m ai.training.editions.write.repeat.roles.twins.verify code
```
