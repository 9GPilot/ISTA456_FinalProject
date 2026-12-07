import math

import numpy as np

from src.config import (DATA_PATH, EXPANSION_WEIGHT, FIELDS, SYSTEMS,
                        SYSTEM_NAMES)
from src.expand import expand_query
from src.index import build_index, load_inventory
from src.text_utils import clean_query, stem_words
from src.typo import fix_typos


def top_ids(scores, limit):
    """
    This function picks the best items from a list of scores. Items with a
    score of zero are left out. If two items tie, the one that comes first in
    the file wins.
    Parameters:
        scores - array of numbers, one score for each item
        limit - number of top items to keep
    Returns:
        list of item numbers, best first
    """
    order = np.argsort(-scores, kind="stable")[:limit]
    return [int(i) for i in order if scores[i] > 0]


def search_boolean(query, index):
    """
    This function finds the items that have every word the user typed. It
    does not put the items in any order. An item either matches or it does
    not.
    Parameters:
        query - string holding what the user typed
        index - dictionary made by build_index
    Returns:
        list of item numbers that match, in file order
    """
    terms = set(stem_words(clean_query(query)))
    if not terms:
        return []
    matches = None
    for term in terms:
        found = set(index["postings"].get(term, {}))
        # Keep only the items that have this word AND all the earlier words.
        matches = found if matches is None else matches & found
    return sorted(matches)


def search_tfidf(query, index, limit=5):
    """
    This function ranks the items with TF-IDF. A word counts more when the
    item has it many times and when few other items have it.
    Parameters:
        query - string holding what the user typed
        index - dictionary made by build_index
        limit - number of top items to keep
    Returns:
        list of item numbers, best match first
    """
    scores = np.zeros(index["num_docs"])
    for term in stem_words(clean_query(query)):
        postings = index["postings"].get(term, {})
        if not postings:
            continue
        idf = math.log(index["num_docs"] / len(postings))
        for doc, count in postings.items():
            scores[doc] += (1 + math.log(count)) * idf
    return top_ids(scores, limit)


def score_bm25(words, index):
    """
    This function gives every item a BM25 score for the given words. It
    scores the name, the tags, and the description separately, then adds
    them up with the field weights from the config file.
    Parameters:
        words - list of word strings to look for
        index - dictionary made by build_index
    Returns:
        array of numbers, one score for each item
    """
    terms = stem_words(words)
    total = np.zeros(index["num_docs"])
    for field, weight in FIELDS.items():
        total += weight * index["bm25"][field].get_scores(terms)
    return total


def search_bm25(query, index, limit=5, use_typo_and_expansion=False):
    """
    This function ranks the items with BM25 and puts the best one first. If
    use_typo_and_expansion is True it also fixes spelling mistakes and adds
    related words, and those extra words count only half as much.
    Parameters:
        query - string holding what the user typed
        index - dictionary made by build_index
        limit - number of top items to keep
        use_typo_and_expansion - True to fix typos and add related words
    Returns:
        list of item numbers, best match first
    """
    words = clean_query(query)
    extra = []
    if use_typo_and_expansion:
        # Fix typos first, so "cinamon" becomes "cinnamon" before we look
        # for related words.
        words = fix_typos(words, index["typo_vocab"])
        extra = expand_query(words)
    scores = score_bm25(words, index)
    if extra:
        scores += EXPANSION_WEIGHT * score_bm25(extra, index)
    return top_ids(scores, limit)


def search(system, query, index, limit=5):
    """
    This function runs one of the four search systems by name.
    Parameters:
        system - string, one of boolean, tfidf, bm25, or bm25_smart
        query - string holding what the user typed
        index - dictionary made by build_index
        limit - number of top items to keep
    Returns:
        list of item numbers, best match first
    """
    if system == "boolean":
        return search_boolean(query, index)[:limit]
    if system == "tfidf":
        return search_tfidf(query, index, limit)
    if system == "bm25":
        return search_bm25(query, index, limit)
    if system == "bm25_smart":
        return search_bm25(query, index, limit, use_typo_and_expansion=True)
    raise ValueError(f"Unknown search system: {system}")


def show_results(rows, label, ids, limit=5):
    """
    This function prints the results on the screen. It prints a title, then
    one line for each item with its id, its name, and where it is stored.
    Parameters:
        rows - list of item dictionaries from load_inventory
        label - string with the title to print
        ids - list of item numbers to print
        limit - most items to print
    Returns:
        None
    """
    print(label)
    for i in ids[:limit]:
        r = rows[i]
        print(f"  {r['item_id']} {r['name']} -> {r['location_room']}, {r['location_shelf']}")


def main():
    """
    This function runs the console program. It loads the inventory and gets
    the search ready, then keeps asking the user for a search. For each
    search it prints the results of all four systems so they can be compared.
    It stops when the user types nothing.
    Parameters:
        None
    Returns:
        None
    """
    try:
        rows = load_inventory(DATA_PATH)
    except (FileNotFoundError, ValueError) as error:
        print(error)
        return
    index = build_index(rows)
    while True:
        query = input("search> ").strip()
        if not query:
            break
        for system in SYSTEMS:
            show_results(rows, SYSTEM_NAMES[system], search(system, query, index))


if __name__ == "__main__":
    main()
