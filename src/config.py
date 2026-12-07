"""
Settings shared by every file in the project. Change a number here and the
whole search tool changes with it.
"""
from pathlib import Path

# Folder paths are built from this file's location, so the code works no
# matter which folder the user runs it from.
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "inventory.csv"
QUERIES_PATH = ROOT / "queries" / "test_queries.md"

# How much a match in each column counts. A match in the name counts the most.
FIELDS = {"name": 3, "tags": 2, "description": 1}

# Small words that do not help a search.
STOP = {"a", "an", "the", "for", "of", "to", "and", "or", "my", "some",
        "something", "stuff", "where", "is", "i", "have"}

# BM25 settings. b is low because every record is only a few words long.
BM25_K1 = 1.5
BM25_B = 0.3

# Words added by query expansion count half as much as the typed words.
EXPANSION_WEIGHT = 0.5

# The four search systems we compare, in the order we print them.
SYSTEMS = ["boolean", "tfidf", "bm25", "bm25_smart"]
SYSTEM_NAMES = {
    "boolean": "Boolean",
    "tfidf": "TF-IDF",
    "bm25": "BM25",
    "bm25_smart": "BM25+typo+expand",
}
