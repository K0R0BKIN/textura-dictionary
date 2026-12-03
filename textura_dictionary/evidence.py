"""Select Wiktextract evidence for article generation."""

from collections.abc import Iterable
from copy import deepcopy
from typing import Any

_ENTRY_FIELDS = (
    "word",
    "pos",
    "etymology_number",
    "etymology_text",
    "tags",
    "topics",
    "redirects",
)
_SENSE_FIELDS = (
    "senseid",
    "head_nr",
    "tags",
    "topics",
    "qualifier",
    "english",
)
_LINKAGE_FIELDS = (
    "word",
    "alt",
    "sense",
    "qualifier",
    "extra",
    "tags",
    "raw_tags",
    "topics",
)
_LINKAGES = ("derived", "related", "proverbs", "synonyms", "antonyms")
_FORM_RELATIONS = ("alt_of", "form_of", "compound_of")
_EXAMPLE_FIELDS = ("text", "type", "ref", "note", "tags", "raw_tags")


def prepare_entries(entries: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Project raw English lookup rows without changing source order or scope.

    The result is JSON-compatible and independent of the input. This does not
    merge, rank, or rewrite senses.
    """
    prepared = []
    for entry in entries:
        evidence = _select(entry, _ENTRY_FIELDS)
        _add_relations(evidence, entry)
        if "senses" in entry:
            evidence["senses"] = [_prepare_sense(sense) for sense in entry["senses"]]
        prepared.append(evidence)
    return deepcopy(prepared)


def _prepare_sense(sense: dict[str, Any]) -> dict[str, Any]:
    evidence = _select(sense, _SENSE_FIELDS)
    glosses = sense.get("glosses")
    if glosses:
        evidence["glosses"] = glosses
    raw_glosses = sense.get("raw_glosses")
    if raw_glosses and raw_glosses != glosses:
        # A differing raw gloss can contain qualifiers not in the cleaned gloss.
        evidence["raw_glosses"] = raw_glosses

    _add_relations(evidence, sense)
    if examples := sense.get("examples"):
        evidence["examples"] = [
            _select(example, _EXAMPLE_FIELDS) for example in examples
        ]
    return evidence


def _add_relations(evidence: dict[str, Any], source: dict[str, Any]) -> None:
    for field in _FORM_RELATIONS:
        if targets := source.get(field):
            evidence[field] = targets
    if any(field in evidence for field in _FORM_RELATIONS) and source.get("links"):
        evidence["links"] = source["links"]

    for field in _LINKAGES:
        if relations := source.get(field):
            evidence[field] = [
                _select(relation, _LINKAGE_FIELDS) for relation in relations
            ]


def _select(source: dict[str, Any], fields: tuple[str, ...]) -> dict[str, Any]:
    return {field: source[field] for field in fields if field in source}
