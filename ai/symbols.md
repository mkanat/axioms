# Similarity from Symbols

Max Kanat-Alexander

December 2026

## Abstract

In [Inference from Similarity](inference.md) we went over how to infer
Similarity answers from pre-existing Similarity answers. However, to do that, we
have to somehow generate those Similarity answers.

This paper goes over two questions:

1. What are the aspects of any system of symbols that we need to infer in order
   to be able to coherently use those symbols (to reason with them, to write
   them coherently, etc.)?
2. How would we analyze existing symbols to determine that information?

## Part I: Mass, Meaning, and Mobility

### The Anatomy of Symbols

We start off by borrowing a concept from Hubbard, [insert citation year]. We use
this concept because it works for our purposes in understanding and using
symbols.

A symbol has three components, which we will define specifically in this way for
this paper:

1. **Mass**: The perceivable part of the symbol itself. In the case of a word,
   the actual written letters and form of the word.
2. **Meaning**: The concept the symbol represents. A single Mass can have
   multiple Meanings. The word "elephant" is not an actual elephant, but it does
   represent the concept of an elephant.
3. **Mobility**: What positions the symbol is allowed to occupy and how it is
   allowed to move between those positions. The word "run" cannot be in every
   position in a sentence.

### Similarity of Masses

Masses themselves can have Similarities. For example, we could know that "`A` is
more similar to `a` than it is to `B`." This is perhaps interesting in
algorithms that do things like detect misspellings, where you could have
alphabetical distance, keyboard distance, etc. between letters represented as
Similarity relationships between the _mass_ of symbols. You could do it with
full words, too: `hat` is more similar to `bat` than to `bar`, purely in terms
of spelling. That's just mass.

### Similarity of Meaning

This is the simplest form of Similarity to reason about:

- `cat` is more like `kitten` than `dog`.
- `young` is more like `kitten` than `cat`.

And so forth. All the word examples in [Inference from Similarity](inference.md)
were about Similarity of Meaning.

One could theoretically start off by trying to take every definition in a good
dictionary (like the Oxford English Dictionary) and produce the minimum
Similarity decisions (per [Inference from Similarity](inference.md)) required to
force the universe of decisions.

However, one would eventually run into the fact that dialects exist, words can
have many meanings, etc. For example, a dictionary may say that "twitch" means
"a small, sudden movement of the human body, often involuntary." It is unlikely
to say that "Twitch" means "a website where people can watch other people do
things." However, that is probably (as of this writing) the most common meaning
of the word Twitch (with a capital T) in the world. This problem is
expansive---words could have many, many more meanings than are in any standard
dictionary.

Thus, there must be some way to infer the actual _used_ Meanings of symbols,
without simply relying on a dictionary. Also, it would be quite arduous to get
humans to manually write out all the Similarity relationships needed to force
all the relationships in any serious dictionary.

### Similarity of Mobility

This is where it starts to get interesting. For example, consider the sentence:

"The _____ ran."

There are numerous words you _could_ put there, and still produce a logical
sentence: man, dog, cat, horse, robot, etc. There are words that would fit
_grammatically_ but which would not make a _logical_ sentence: forest, rock,
house, book, etc. And there are words you can't put there at all, grammatically:
blue, the, pretty, around, etc.

We know, because we have an education in grammar, that there is something called
a "noun" that needs to go there. We know that a "noun" is "a person, place, or
thing." That's basic elementary-school education.

Now, we could possibly deduce that something is "a noun" through Similarity of
Meaning. "`house` is more like `animal` than `walk`," and so forth. Maybe that
would get us somewhere. However, it seems very unlikely that it would allow us
to infer the rules for how to actually _construct_ a sentence. There are rules
there that are fundamentally about sequence, or position, not just "what
grammatical function does this word play?"

So what if we didn't know grammar? What if we just had a language to look at,
and we didn't know how to speak it, but we needed to figure out how to write
sentences anyway? After all, that's what any AI model is doing when it tries to
"learn" a language. It needs to pick up the _pattern_ of the language, somehow,
not just a set of concepts for what words mean.

How might we do that? Well, what if instead we considered the _Mobility_ of
words? What positions are they allowed to occupy? How are those positions
allowed to change?

Consider the following:

| Sentence             | dog | truck | blue | quickly | ran |
| -------------------- | --- | ----- | ---- | ------- | --- |
| The ___ disappeared. | ✓   | ✓     |      |         |     |
| I saw a ___.         | ✓   | ✓     |      |         |     |
| A ___ truck.         |     |       | ✓    |         |     |
| He ran ___.          |     |       |      | ✓       |     |
| The dog ___ away.    |     |       |      |         | ✓   |

We could use that table to ask an interesting question: Is the Mobility of "dog"
more similar to the Mobility of "truck" or "ran"? Without knowing anything about
grammar, we can see obviously that "dog" is somehow more similar to "truck."

## Part II: Determining Mobility

Okay, so we have some idea that there are three types of Similarity we could
have between symbols. Given a set of symbols, how might we figure out what the
correct Similarity relationships are, without having to have humans just input a
ton of data?

Mobility is, I believe, the most interesting aspect of symbols to determine, and
also the one that provides the most clarity to other forms of Similarity, so we
will start with it first.

### The Geometry of a Sentence

This paper applies to all forms of symbols, but we will mostly use human
language as examples in this paper.

Let's look at a sentence, and give each word or symbol a number:

| The | quick | brown | fox | jumped | over | the | lazy | dog |  .  |
| :-: | :---: | :---: | :-: | :----: | :--: | :-: | :--: | :-: | :-: |
|  1  |   2   |   3   |  4  |   5    |  6   |  7  |  8   |  9  | 10  |

So, just looking at that sentence alone, we see a few interesting facts in terms
of the positions of the symbols:

- Quick is equally similar to The and brown.
- Brown is more similar to quick than to jumped.
- Fox is equally similar to quick and over.
- Jumped is equally similar to The and dog.
- Jumped is equally similar to fox and over.
- Dog is equally similar to lazy and the period.

There are, in fact, 360 individual Similarity answers that could be written
about that sentence alone.

### Forcing Answers With Collections

Per Part III of [Inference from Similarity](inference.md), we could force all
360 Similarity answers for the above sentence with Collection decisions, simply
by pointing out that each symbol is the midpoint of the two symbols around it.
We can do this two ways.

First, if we allow nested Collections, the answers that force the geometry of
the sentence are:

- $(1,3) \mathrel{-} 2 \mathrel{-} (2,(1,3))$
- $(2,4) \mathrel{-} 3 \mathrel{-} (3,(2,4))$
- $(3,5) \mathrel{-} 4 \mathrel{-} (4,(3,5))$
- $(4,6) \mathrel{-} 5 \mathrel{-} (5,(4,6))$
- $(5,7) \mathrel{-} 6 \mathrel{-} (6,(5,7))$
- $(6,8) \mathrel{-} 7 \mathrel{-} (7,(6,8))$
- $(7,9) \mathrel{-} 8 \mathrel{-} (8,(7,9))$
- $(8,10) \mathrel{-} 9 \mathrel{-} (9,(8,10))$

If we only allow simple Collections (with just two Entities in them) the answers
must be:

- $2 \mathrel{-} 1 \mathrel{-} (1,3)$
- $3 \mathrel{-} 2 \mathrel{-} (2,4)$
- $4 \mathrel{-} 3 \mathrel{-} (3,5)$
- $5 \mathrel{-} 4 \mathrel{-} (4,6)$
- $6 \mathrel{-} 5 \mathrel{-} (5,7)$
- $7 \mathrel{-} 6 \mathrel{-} (6,8)$
- $8 \mathrel{-} 7 \mathrel{-} (7,9)$
- $9 \mathrel{-} 8 \mathrel{-} (8,10)$
- $(2,10) \mathrel{-} (1,10) \mathrel{-} (1,9)$

The first eight establish that each successive step is at least as long as the
preceding step. The ninth establishes that the first and last steps are equally
long.

It is perhaps an interesting note that if Collections represent midpoints, then
arithmetically the last one is saying "5.5 is equally similar to 6 and 5," which
is true. In fact, since we assigned numbers, we also could have just skipped all
of this and used arithmetic to do distances between words. That's generally true
whenever any geometric relationship is a line with equal distance between all
the Entities.

### Analyzing a Sentence as Collections

Back to our sentence:

| The | quick | brown | fox | jumped | over | the | lazy | dog |  .  |
| :-: | :---: | :---: | :-: | :----: | :--: | :-: | :--: | :-: | :-: |
|  1  |   2   |   3   |  4  |   5    |  6   |  7  |  8   |  9  | 10  |

Let's break it down as a series of Collections.

| Collection     | Position |
| -------------- | -------: |
| (The, quick)   |      1.5 |
| (quick, brown) |      2.5 |
| (brown, fox)   |      3.5 |
| (fox, jumped)  |      4.5 |
| (jumped, over) |      5.5 |
| (over, the)    |      6.5 |
| (the, lazy)    |      7.5 |
| (lazy, dog)    |      8.5 |

We can now ask questions about the relationship between Collections, or between
an individual word and a Collection.

For example:

- `jumped` is equally similar to `(brown, fox)` and `(over, the)`.
- `(quick, brown)` is more similar to `the` than `over`.

We can also compare the _distance_ between words. If we use $d(A,B)$ to
represent the distance between A and B, then
$d(\text{brown}, \text{fox}) = d(\text{lazy}, \text{dog})$ and
$d(\text{quick},\text{fox}) = d(\text{the}_7,\text{dog})$. Once again, since
we've assigned numeric positions to all the words, we could also have done all
of this with arithmetic, once again.

### Aligning Sentences

There's an old trick from lexicography, the science of dictionary creation. You
take a bunch of sentences and line them up on a particular word, and the
different possible meanings of that word become apparent.

With Similarity, theoretically we can do one better.

Let's look at just two parts of our sentence.

1. The quick brown fox
2. the lazy dog

Suppose we superimpose them, aligning fox and dog at zero.

| −3  | −2    | −1    | 0   |
| --- | ----- | ----- | --- |
| The | quick | brown | fox |
|     | the   | lazy  | dog |

Now we discover that brown and lazy occupy exactly the same position relative to
fox and dog, respectively.

Let's add some more sentences.

| −3  | −2    | −1     | 0        |
| --- | ----- | ------ | -------- |
| The | quick | brown  | fox      |
|     | the   | lazy   | dog      |
|     | a     | red    | car      |
|     | the   | tall   | man      |
| A   | very  | large  | building |
|     | my    | little | sister   |

Imagine that we knew absolutely nothing about the English language except for
the geometry of these sentences and the identities of the symbols.

We might start to infer that:

- Brown, lazy, red, tall, large, and little have similar Mobility.
- Fox, dog, car, man, building, and sister have similar Mobility.
- The, a, and my have similar Mobility.

We haven't had to tell the system what an adjective is, what a noun is, or any
other part of speech.

### Position vs Mobility

This starts to give us an idea about the difference between _position_ and
_Mobility_:

**Position is where a symbol is. Mobility is where a symbol _can_ be.**

A single sentence gives us information about Position. Multiple sentences give
us evidence about Mobility.

Consider the following sentences.

- The dog ran.
- The dog quickly ran.
- The dog ran quickly.
- Quickly, the dog ran.

If we hold the position of "ran" fixed at zero, we discover the following
positions for "quickly."

| Sentence              | Relative position of quickly |
| --------------------- | ---------------------------: |
| The dog quickly ran.  |                           −1 |
| The dog ran quickly.  |                           +1 |
| Quickly, the dog ran. |                           −3 |

We're starting to establish something about the freedom of movement of "quickly"
relative to "ran."

### Direction

It is worth noting that the symbols in these two sets of words have identical
distances, if you _just_ consider Similarity and don't do signed arithmetic:

1. The quick brown fox jumped over the lazy dog.
2. .dog lazy the over jumped fox brown quick The

If you have this problem, it is relatively simply solved by either having a
"Start of Sentence" Entity or an "End of Sentence" Entity (or both) and
comparing Similarity to either of them. Then you can determine the ordering of
any word by its Similarity to the Start or End.

### Multiple Meanings

In our sentence the word "the" appears twice. This is mostly solved by assigning
positions to the symbols, but could also be solved by a mechanism to infer the
Meaning of the symbol, so that we know in advance that the two symbols are
different.

### Alignment by Mass

Above, we aligned sentences purely by us already knowing what a part of speech
was. Obviously, a computer can't do that. So we need some mechanism to align
sentences in order to get Mobility data out of them.

The simplest way to align sentences is by the Mass of the symbols.

Consider these sentences, aligned on the word "jumped."

| −4  | −3    | −2     | −1   | 0      | +1     | +2  | +3     | +4    |
| --- | ----- | ------ | ---- | ------ | ------ | --- | ------ | ----- |
| The | quick | brown  | fox  | jumped | over   | the | lazy   | dog   |
|     |       | The    | cat  | jumped | onto   | the | table  |       |
|     |       | A      | man  | jumped | into   | the | cold   | water |
|     | The   | little | girl | jumped | across | the | stream |       |

Immediately, we have evidence of Mobility Similarity between:

- fox, cat, man, girl
- over, onto, into, across
- lazy, cold

We also discover that "the" has occurred at +2 in every single example.

We could repeat this procedure for every word in the vocabulary, using each word
as the origin of its own coordinate system.

There would be problems, though. We would have to have a truly enormous corpus
of sentences, because we would need many, many examples of the use of every
single word in order to get enough information about how they are all relatively
positioned. Also, we would likely get confused about the same word being used
with multiple Meanings.

### Alignment by Meaning

What if instead, we start off with certain Meanings already nailed down? Then we
could use Meanings to align sentences by words that are the most similar to each
other. For example, let's align a bunch of sentences on words that all seem to
be the most similar to "jumped":

| −3  | −2     | −1     | 0      | +1     | +2  | +3     |
| --- | ------ | ------ | ------ | ------ | --- | ------ |
| The | brown  | fox    | jumped | over   | the | fence  |
|     | The    | dog    | leapt  | across | the | stream |
|     | A      | rabbit | hopped | into   | the | bushes |
| The | little | boy    | sprang | from   | his | chair  |

Now we're discovering Mobility relationships between symbols that don't
necessarily occur in sentences containing any identical words.

### Alignment of Collections

Consider:

1. The fox jumped over the dog.
2. The quick brown fox jumped over the lazy dog.

We could check the alignment of `(the, fox)`.

|     |       |       |     |
| --- | ----- | ----- | --- |
| The |       |       | fox |
| The | quick | brown | fox |

Now we've learned something different. We've discovered that additional symbols
can occur between two particular symbols.

We could then investigate which other symbols have the Mobility necessary to
occupy that interval.

The distance between "the" and "fox" is also information about Mobility.

### Alignment by Mobility

Once we start to learn something about Mobility, we can actually align sentences
by Mobility Similarity itself!

For example, consider these two sentences:

1. The dog chased the cat.
2. The wolf pursued the rabbit.

We could align those on "dog" and "wolf" or "chased" and "pursued" or "cat" and
"rabbit." All of those could be words for which we determined similar Mobility
elsewhere.

### A Recursive Process for Learning

Once we can align by Mobility, we could potentially use that information to
learn more about _Meaning_. In other words, there is potentially a recursive
and/or reciprocal process:

- Mass helps us discover Mobility.
- Mobility helps us discover Meaning.
- Meaning helps us discover Mobility.

It is possible we could do this without any starting Meaning associations at all
(that is, no starting dictionary necessary, just give us sentences and we
determine the structure of the language through a form of recursive
lexicography).
