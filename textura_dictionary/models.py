from dataclasses import dataclass


@dataclass
class Word:
    id: int
    word: str
    language: str


@dataclass
class Entry:
    headword: str


@dataclass
class Article:
    word: str
    language: str
    entries: list[Entry]
