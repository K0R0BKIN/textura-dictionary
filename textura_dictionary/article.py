from dataclasses import dataclass


@dataclass
class Article:
    headword: str
    language: str = "en"
