from dataclasses import dataclass


@dataclass
class Entry:
    headword: str


@dataclass
class Article:
    word: str
    language: str
    entries: list[Entry]
