from textura_dictionary.wiktionary import normalize


def test_normalize_removes_unused_fields():
    example = {
        "text": "Set the tray there.",
        "type": "example",
        "bold_text_offsets": [[0, 3]],
        "bold_roman_offsets": [[0, 3]],
        "bold_translation_offsets": [[0, 3]],
        "bold_literal_offsets": [[0, 3]],
    }
    entry = {
        "word": "set",
        "lang": "English",
        "lang_code": "en",
        "translations": [{"word": "poser"}],
        "categories": ["English verbs"],
        "etymology_links": [["settan", "settan#Old English"]],
        "forms": [{"form": "sets", "links": [["sets", "sets#English"]]}],
        "senses": [
            {
                "glosses": ["To put down."],
                "categories": ["English terms with usage examples"],
                "links": [["put", "put#Verb"]],
                "examples": [example],
            }
        ],
    }

    normalize(entry)

    assert entry == {
        "word": "set",
        "forms": [{"form": "sets"}],
        "senses": [
            {
                "glosses": ["To put down."],
                "examples": [{"text": "Set the tray there.", "type": "example"}],
            }
        ],
    }


def test_normalize_preserves_descendant_language():
    entry = {
        "word": "bank",
        "senses": [{}],
        "descendants": [{"word": "bang", "lang": "Bislama", "lang_code": "bi"}],
    }

    normalize(entry)

    assert entry["descendants"] == [
        {"word": "bang", "lang": "Bislama", "lang_code": "bi"}
    ]
