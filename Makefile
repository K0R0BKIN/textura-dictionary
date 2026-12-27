.DELETE_ON_ERROR:

.PHONY: wiktionary publish migrate

wiktionary: data/interim/wiktionary.sqlite

data/interim/wiktionary.sqlite: data/raw/raw-wiktextract-data.jsonl.gz scripts/import-wiktionary.sql Makefile
	mkdir -p $(@D)
	rm -f $@
	duckdb -bail -f scripts/import-wiktionary.sql
	sqlite3 -bail $@ "CREATE INDEX entries_word_idx ON entries(word);"

publish:
	uv run --env-file .env.local python -m textura_dictionary.publish

migrate:
	dbmate --env-file .env.local --no-dump-schema migrate
