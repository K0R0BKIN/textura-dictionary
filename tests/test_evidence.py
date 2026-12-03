import json
import sqlite3
import unittest
from contextlib import closing

from textura_dictionary.evidence import prepare_entries
from textura_dictionary.wiktionary import lookup


class PrepareEntriesTests(unittest.TestCase):
    def test_projects_nested_senses_without_flattening_or_mutating_them(self):
        entries = [
            {
                "word": "vessel",
                "pos": "noun",
                "etymology_number": 2,
                "etymology_text": "From an earlier form.",
                "categories": ["English nouns"],
                "etymology_templates": [{"name": "inh"}],
                "senses": [
                    {
                        "glosses": ["A container.", "One used in a laboratory."],
                        "raw_glosses": [
                            "A container.",
                            "(chemistry) One used in a laboratory.",
                        ],
                        "topics": ["chemistry"],
                        "senseid": ["en:vessel:lab"],
                        "examples": [
                            {
                                "text": "Rinse the vessel first.",
                                "type": "quotation",
                                "ref": "Example source",
                                "bold_text_offsets": [[10, 16]],
                            }
                        ],
                        "translations": [{"word": "récipient"}],
                    },
                    {
                        "glosses": ["A ship."],
                        "raw_glosses": ["A ship."],
                        "tags": ["formal"],
                    },
                ],
            }
        ]

        prepared = prepare_entries(entries)

        self.assertEqual(
            prepared,
            [
                {
                    "word": "vessel",
                    "pos": "noun",
                    "etymology_number": 2,
                    "etymology_text": "From an earlier form.",
                    "senses": [
                        {
                            "glosses": ["A container.", "One used in a laboratory."],
                            "raw_glosses": [
                                "A container.",
                                "(chemistry) One used in a laboratory.",
                            ],
                            "topics": ["chemistry"],
                            "senseid": ["en:vessel:lab"],
                            "examples": [
                                {
                                    "text": "Rinse the vessel first.",
                                    "type": "quotation",
                                    "ref": "Example source",
                                }
                            ],
                        },
                        {
                            "glosses": ["A ship."],
                            "tags": ["formal"],
                        },
                    ],
                }
            ],
        )
        prepared[0]["senses"][0]["glosses"].append("Output-only change.")
        self.assertEqual(len(entries[0]["senses"][0]["glosses"]), 2)
        self.assertIn("raw_glosses", entries[0]["senses"][0])

    def test_keeps_form_and_alternative_targets_at_the_source_scope(self):
        entries = [
            {
                "word": "saw",
                "pos": "noun",
                "senses": [{"glosses": ["A cutting tool."]}],
            },
            {
                "word": "saw",
                "pos": "verb",
                "alt_of": [{"word": "saye", "extra": "archaic"}],
                "senses": [
                    {"glosses": ["To cut."], "related": [{"word": "sawing"}]},
                    {
                        "tags": ["past", "form-of"],
                        "form_of": [{"word": "see", "extra": "simple past"}],
                        "links": [["see", "see#English"]],
                    },
                ],
            },
        ]

        noun, verb = prepare_entries(entries)

        self.assertEqual(noun["senses"][0]["glosses"], ["A cutting tool."])
        self.assertEqual(verb["alt_of"], [{"word": "saye", "extra": "archaic"}])
        self.assertNotIn("form_of", verb)
        self.assertNotIn("form_of", verb["senses"][0])
        self.assertEqual(verb["senses"][0]["related"], [{"word": "sawing"}])
        self.assertEqual(verb["senses"][1], entries[1]["senses"][1])

    def test_keeps_phrase_qualifiers_and_raw_gloss_fallback(self):
        entry = {
            "word": "example",
            "pos": "noun",
            "derived": [
                {
                    "word": "set an example",
                    "sense": "model for others",
                    "qualifier": "often figurative",
                    "urls": ["https://example.com/unused"],
                }
            ],
            "senses": [
                {
                    "glosses": [],
                    "raw_glosses": ["(formal) A model."],
                    "examples": [{"text": "She set an example."}],
                },
                {"tags": ["no-gloss"]},
            ],
        }

        (prepared,) = prepare_entries([entry])

        self.assertEqual(
            prepared["derived"],
            [
                {
                    "word": "set an example",
                    "sense": "model for others",
                    "qualifier": "often figurative",
                }
            ],
        )
        self.assertEqual(
            prepared["senses"],
            [
                {
                    "raw_glosses": ["(formal) A model."],
                    "examples": [{"text": "She set an example."}],
                },
                {"tags": ["no-gloss"]},
            ],
        )

    def test_accepts_lookup_rows_and_leaves_exact_case_matching_intact(self):
        entries = [
            {"word": "Polish", "pos": "name", "senses": [{"glosses": ["A language."]}]},
            {
                "word": "polish",
                "pos": "verb",
                "senses": [{"glosses": ["To make shiny."]}],
            },
        ]
        with closing(sqlite3.connect(":memory:")) as conn:
            conn.execute("CREATE TABLE entries (word TEXT, data TEXT)")
            conn.executemany(
                "INSERT INTO entries VALUES (?, ?)",
                [(entry["word"], json.dumps(entry)) for entry in entries],
            )
            self.assertEqual(prepare_entries(lookup(conn, "Polish")), entries[:1])
            self.assertEqual(prepare_entries(lookup(conn, "polish")), entries[1:])
            self.assertEqual(prepare_entries(lookup(conn, "missing")), [])
