from .models import Article, Entry, Word


def generate_article(target: Word) -> Article:
    return Article(
        word=target.word,
        language=target.language,
        entries=[Entry(headword=target.word)],
    )
