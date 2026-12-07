import csv

from rank_bm25 import BM25Okapi

from src.config import FIELDS, BM25_K1, BM25_B
from src.expand import SYN
from src.text_utils import words_of, stem_words


def load_inventory(path):
    """
    This function opens the inventory file and reads it row by row. Each row
    is one item, and it is saved as a dictionary where the column names are
    the keys. It stops with a clear message if the file is missing or empty
    or if a needed column is not there.
    Parameters:
        path - Path or string holding the file name and file type
    Returns:
        list of dictionaries, one dictionary for each item
    """
    try:
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except FileNotFoundError:
        raise FileNotFoundError(f"Inventory file not found: {path}")
    if not rows:
        raise ValueError(f"Inventory file has no items: {path}")
    for column in list(FIELDS) + ["item_id", "location_room", "location_shelf"]:
        if column not in rows[0]:
            raise ValueError(f"Inventory file is missing the '{column}' column")
    return rows


def build_index(rows):
    """
    This function gets everything ready for searching. It builds an inverted
    index (a map from each word to the items that have it, and how many times
    counting the field weights). It also makes one BM25 tool for each field
    and a list of every real word, which the typo fixer uses.
    Parameters:
        rows - list of item dictionaries from load_inventory
    Returns:
        dictionary holding the postings, the bm25 tools, the word list, and
        the number of items
    """
    postings = {}  # stemmed word -> {item number: weighted count}
    vocab = set()  # every raw word in the inventory
    bm25_tools = {}

    # One BM25 tool per field, so a name match can count more than a tag match.
    for field in FIELDS:
        corpus = [stem_words(words_of(row[field])) for row in rows]
        bm25_tools[field] = BM25Okapi(corpus, k1=BM25_K1, b=BM25_B)

    # The inverted index. A word in the name adds 3, in the tags 2, and in
    # the description 1, so one number holds the field weights too.
    for i, row in enumerate(rows):
        for field, weight in FIELDS.items():
            words = words_of(row[field])
            vocab.update(words)
            for term in stem_words(words):
                counts = postings.setdefault(term, {})
                counts[i] = counts.get(i, 0) + weight

    return {
        "postings": postings,
        "bm25": bm25_tools,
        "num_docs": len(rows),
        # The synonym words are real words too, so the typo fixer leaves
        # words like "drink" alone even though no item has them.
        "typo_vocab": sorted(vocab | set(SYN)),
    }
