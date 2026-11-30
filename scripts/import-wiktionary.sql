INSTALL sqlite;
LOAD sqlite;

ATTACH 'data/interim/wiktionary.sqlite'
AS wiktionary (TYPE SQLITE);

CREATE TABLE wiktionary.entries AS
SELECT
  json->>'word' AS word,
  CAST(json AS VARCHAR) AS data
FROM read_ndjson_objects(
  'data/raw/raw-wiktextract-data.jsonl.gz'
)
WHERE (json->>'lang_code') = 'en';

DETACH wiktionary;
