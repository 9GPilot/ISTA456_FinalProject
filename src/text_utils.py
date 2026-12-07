import re
from nltk.stem import PorterStemmer

from src.config import STOP

_stemmer = PorterStemmer()


def words_of(text):
    """
    This function takes a piece of text and cuts it into small lowercase
    words. It throws away commas, dashes, and other symbols.
    Parameters:
        text - string with the text to cut up
    Returns:
        list of lowercase word strings
    """
    return re.findall(r"[a-z0-9]+", text.lower())


def stem_words(words):
    """
    This function shortens each word to its base form so that words like
    nut and nuts look the same to the search.
    Parameters:
        words - list of word strings
    Returns:
        list of word strings that have been shortened
    """
    return [_stemmer.stem(w) for w in words]


def clean_query(query):
    """
    This function turns what the user typed into a list of words. It also
    removes small words like the and for because they do not help the search.
    Parameters:
        query - string holding what the user typed
    Returns:
        list of lowercase word strings without the small words
    """
    return [w for w in words_of(query) if w not in STOP]
