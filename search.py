import csv, re
from nltk.stem import PorterStemmer
from rank_bm25 import BM25Okapi
from typo import fix_typos
from expand import expand_query, SYN

FIELDS = {"name": 3, "tags": 2, "description": 1}  # field weights
STOP = ["a", "an", "the", "for", "of", "to", "and", "or", "my", "some", "something", "stuff", "where", "is", "i", "have"]
stem = PorterStemmer().stem


def load(path="inventory.csv"):
    """
    This function opens the inventory file and reads it row by row. Each row
    is one item, and it is saved as a dictionary where the column names are
    the keys.
    Parameters:
        path - string holding the file name and file type
    Returns:
        list of dictionaries, one dictionary for each item
    """
    f = open(path)
    retVal = list(csv.DictReader(f))
    f.close()
    return retVal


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


def tok(words):
    """
    This function shortens each word to its base form so that words like
    nut and nuts look the same to the search.
    Parameters:
        words - list of word strings
    Returns:
        list of word strings that have been shortened
    """
    return [stem(w) for w in words]


def clean(q):
    """
    This function turns what the user typed into a list of words. It also
    removes small words like the and for because they do not help the search.
    Parameters:
        q - string holding what the user typed
    Returns:
        list of lowercase word strings without the small words
    """
    return [w for w in words_of(q) if w not in STOP]


def build(rows):
    """
    This function gets everything ready for searching. It makes one BM25
    search tool for each field (name, tags, description). It also saves a set
    of words for each item, and a list of every word in the inventory.
    Parameters:
        rows - list of item dictionaries from the load function
    Returns:
        dictionary holding the bm25 tools, the word sets, and the word list
    """
    index = {"bm25": {}, "docs": [], "vocab": set()}
    for f in FIELDS:
        index["bm25"][f] = BM25Okapi([tok(words_of(r[f])) for r in rows], b=0.3)
    for r in rows:
        words = words_of(" ".join([r[f] for f in FIELDS]))
        index["docs"].append(set(tok(words)))
        index["vocab"].update(words)
    index["vocab"] = sorted(index["vocab"])
    return index


def boolean(q, index):
    """
    This function finds the items that have every word the user typed. It
    does not put the items in any order. An item either matches or it does
    not.
    Parameters:
        q - string holding what the user typed
        index - dictionary made by the build function
    Returns:
        list of row numbers for the items that match
    """
    terms = set(tok(clean(q)))
    return [i for i, d in enumerate(index["docs"]) if terms and terms <= d]


def score(words, index):
    """
    This function gives every item a score for the given words. It scores
    the name, the tags, and the description separately, then adds them up.
    A match in the name counts 3 times, tags count 2 times, and the
    description counts 1 time.
    Parameters:
        words - list of word strings to look for
        index - dictionary made by the build function
    Returns:
        array of numbers, one score for each item
    """
    total = 0
    for f, w in FIELDS.items():
        total = total + w * index["bm25"][f].get_scores(tok(words))
    return total


def bm25(q, index, smart=False, k=5):
    """
    This function finds the best items for what the user typed and puts the
    best one first. If smart is True it also fixes spelling mistakes and adds
    extra related words, and those extra words count only half as much.
    Parameters:
        q - string holding what the user typed
        index - dictionary made by the build function
        smart - True to fix typos and add related words, False to skip that
        k - number of top items to keep
    Returns:
        list of row numbers, best match first
    """
    words = clean(q)
    extra = []
    if smart:
        words = fix_typos(words, index["vocab"] + list(SYN))
        extra = expand_query(words)
    s = score(words, index)
    if extra:
        s = s + 0.5 * score(extra, index)  # expansion terms count half
    return [i for i in s.argsort()[::-1][:k] if s[i] > 0]


def show(rows, label, ids):
    """
    This function prints the results on the screen. It prints a title, then
    one line for each item with its id, its name, and where it is stored.
    Parameters:
        rows - list of item dictionaries from the load function
        label - string with the title to print
        ids - list of row numbers to print
    Returns:
    None
    """
    print(label)
    for i in ids[:5]:
        r = rows[i]
        print(f"  {r['item_id']} {r['name']} -> {r['location_room']}, {r['location_shelf']}")


def main():
    """
    This function runs the program. It loads the inventory and gets the
    search ready, then keeps asking the user for a search. For each search it
    prints the boolean results, the bm25 results, and the bm25 results with
    typo fixing and extra words. It stops when the user types nothing.
    Parameters:
        None
    Returns:
        None
    """
    rows = load()
    index = build(rows)
    while True:
        q = input("search> ").strip()
        if not q:
            break
        show(rows, "boolean", boolean(q, index))
        show(rows, "bm25", bm25(q, index))
        show(rows, "bm25+typo+expand", bm25(q, index, True))

## This is needed so that when we do evaluate and import this, main will not run 
if __name__ == "__main__":
    main()