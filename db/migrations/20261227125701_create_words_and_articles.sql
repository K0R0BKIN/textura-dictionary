-- migrate:up
CREATE TABLE words (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    word text NOT NULL,
    language text NOT NULL,
    UNIQUE (word, language)
);

CREATE TABLE articles (
    word_id bigint PRIMARY KEY REFERENCES words(id),
    data jsonb NOT NULL
);

-- migrate:down
DROP TABLE articles;
DROP TABLE words;
