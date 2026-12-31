"""Count coverage and source markers without displaying dictionary text."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.corpus.entries.lookup import connect

if TYPE_CHECKING:
    import sqlite3

QUERIES = (
    """
    SELECT count(*) AS entries, count(DISTINCT head) AS heads,
        sum(source = 'thesaurus') AS thesaurus, sum(source <> '' AND source <> 'thesaurus') AS other,
        sum(pos = '') AS no_pos, sum(title <> '') AS original_titles
    FROM entries
    """,
    """
    SELECT count(*) AS senses, sum(glosses <> '[]') AS glossed,
        sum(glosses = '[]') AS no_glosses, sum(raw_glosses <> '[]') AS raw_glosses
    FROM senses
    """,
    """
    SELECT count(*) AS forms, count(DISTINCT form) AS distinct_forms,
        sum(source = 'conjugation') AS conjugation,
        sum(source = 'declension') AS declension,
        sum(tags LIKE '%"alternative"%') AS alternative FROM forms
    """,
    """
    SELECT coalesce(nullif(kind, ''), 'unspecified') AS example_type,
        count(*) AS examples, sum(offsets <> '[]') AS marked,
        sum(text = '') AS no_text, sum(reference <> '') AS cited
    FROM examples GROUP BY kind ORDER BY kind
    """,
    """
    SELECT kind, count(*) AS links,
        sum(r.source = '' AND e.source = '' AND r.sense >= 0) AS local_sense,
        sum(r.source = '' AND e.source = '' AND r.sense = -1) AS local_entry,
        sum(r.source <> '' OR e.source <> '') AS marked,
        sum(r.source GLOB 'Thesaurus:*') AS from_thesaurus,
        sum(target = head) AS same, sum(target = '') AS missing,
        sum(tags LIKE '%"alternative"%') AS alternative
    FROM relations AS r JOIN entries AS e ON r.entry = e.id
    GROUP BY kind ORDER BY kind
    """,
    """
    SELECT count(*) AS alt_of_sense, sum(s.tags LIKE '%"alternative"%') AS alternative,
        sum(s.tags LIKE '%"misspelling"%') AS misspelling,
        sum(s.tags LIKE '%"abbreviation"%') AS abbreviation, sum(s.tags LIKE '%"obsolete"%') AS obsolete
    FROM relations AS r JOIN senses AS s USING(entry, sense)
    WHERE r.kind = 'alt_of'
    """,
    """
    WITH local AS (
        SELECT e.head, r.target, r.entry, r.sense,
            max(r.kind = 'synonyms') AS syn, max(r.kind = 'antonyms') AS ant
        FROM relations AS r JOIN entries AS e ON r.entry = e.id
        WHERE e.source = '' AND r.source = '' AND r.sense >= 0
            AND r.kind IN ('synonyms', 'antonyms') AND e.head <> r.target AND r.target <> ''
        GROUP BY e.head, r.target, r.entry, r.sense
    ), by_entry AS (
        SELECT head, target, entry, max(syn) AS syn, max(ant) AS ant,
            max(syn AND ant) AS same_sense
        FROM local GROUP BY head, target, entry
    ), pairs AS (
        SELECT head, target, max(syn) AS syn, max(ant) AS ant,
            max(syn AND ant) AS same_entry, max(same_sense) AS same_sense
        FROM by_entry
        GROUP BY head, target
    )
    SELECT count(*) AS directed_pairs, sum(syn) AS synonyms, sum(ant) AS antonyms,
        sum(syn AND ant) AS both_labels, sum(same_entry) AS same_entry, sum(same_sense) AS same_sense
    FROM pairs
    """,
)


def summarize(db: sqlite3.Connection) -> None:
    """Print a sequence of tables with headers."""
    for query in QUERIES:
        cursor = db.execute(query)
        print(*(d[0] for d in cursor.description), sep="\t")
        for row in cursor:
            print(*row, sep="\t")


if __name__ == "__main__":
    with connect() as connection:
        summarize(connection)
