CREATE TABLE entries (
    id INTEGER PRIMARY KEY,
    head TEXT NOT NULL,
    pos TEXT NOT NULL,
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    line INTEGER NOT NULL,
    start INTEGER NOT NULL,
    bytes INTEGER NOT NULL
);

CREATE TABLE senses (
    entry INTEGER NOT NULL,
    sense INTEGER NOT NULL,
    glosses TEXT NOT NULL,
    tags TEXT NOT NULL,
    raw_glosses TEXT NOT NULL,
    PRIMARY KEY (entry, sense)
) WITHOUT ROWID;

CREATE TABLE forms (
    entry INTEGER NOT NULL,
    ordinal INTEGER NOT NULL,
    form TEXT NOT NULL,
    tags TEXT NOT NULL,
    source TEXT NOT NULL,
    PRIMARY KEY (entry, ordinal)
) WITHOUT ROWID;

CREATE TABLE relations (
    entry INTEGER NOT NULL,
    sense INTEGER NOT NULL,
    kind TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    target TEXT NOT NULL,
    source TEXT NOT NULL,
    hint TEXT NOT NULL,
    tags TEXT NOT NULL,
    PRIMARY KEY (entry, sense, kind, ordinal)
) WITHOUT ROWID;

CREATE TABLE examples (
    entry INTEGER NOT NULL,
    sense INTEGER NOT NULL,
    ordinal INTEGER NOT NULL,
    kind TEXT NOT NULL,
    text TEXT NOT NULL,
    reference TEXT NOT NULL,
    offsets TEXT NOT NULL,
    PRIMARY KEY (entry, sense, ordinal)
) WITHOUT ROWID;
