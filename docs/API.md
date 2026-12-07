# API Reference

Every function in the project, with its docstring. This file was generated from the code, so it matches the source.
Settings (file paths, field weights, BM25 numbers, stop words) live in `src/config.py`.

## `src/expand.py`

### `expand_query(words)`

```text
This function looks at each word and checks the SYN dictionary for
related words. For example snack gives nuts, chips, and crackers. The
original words are not included in the answer.
Parameters:
    words - list of word strings from the user
Returns:
    list of extra word strings, empty if there are none
```

## `src/index.py`

### `load_inventory(path)`

```text
This function opens the inventory file and reads it row by row. Each row
is one item, and it is saved as a dictionary where the column names are
the keys. It stops with a clear message if the file is missing or empty
or if a needed column is not there.
Parameters:
    path - Path or string holding the file name and file type
Returns:
    list of dictionaries, one dictionary for each item
```

### `build_index(rows)`

```text
This function gets everything ready for searching. It builds an inverted
index (a map from each word to the items that have it, and how many times
counting the field weights). It also makes one BM25 tool for each field
and a list of every real word, which the typo fixer uses.
Parameters:
    rows - list of item dictionaries from load_inventory
Returns:
    dictionary holding the postings, the bm25 tools, the word list, and
    the number of items
```

## `src/inventory_editor.py`

### `check_item(item)`

```text
This function checks that the values for an item follow the rules in the
tagging guide. It stops with a clear message if one of them breaks a rule.
Parameters:
    item - dictionary of column names and the new values to check
Returns:
    None
```

### `clean_tags(tags)`

```text
This function tidies a tag string so it follows the tagging guide. It
makes the tags lowercase and removes extra spaces around the semicolons.
Parameters:
    tags - string of tags separated by semicolons
Returns:
    string of tidy tags separated by semicolons
```

### `next_item_id(rows, room)`

```text
This function makes the next free item id for a room. If the pantry
already has P001 to P072, the next id is P073.
Parameters:
    rows - list of item dictionaries from load_inventory
    room - string holding the room name
Returns:
    string holding the new item id
```

### `write_inventory(path, rows)`

```text
This function saves all the items back to the inventory file.
Parameters:
    path - Path or string holding the file name and file type
    rows - list of item dictionaries to save
Returns:
    None
```

### `add_item(path, item)`

```text
This function adds a new item to the inventory file. It gives the item
the next free id for its room.
Parameters:
    path - Path or string holding the file name and file type
    item - dictionary with name, tags, description, location_room,
           location_shelf, quantity, and expiry
Returns:
    string holding the new item id
```

### `edit_item(path, item_id, changes)`

```text
This function changes one or more columns of an item that is already in
the inventory file. The item id itself cannot be changed.
Parameters:
    path - Path or string holding the file name and file type
    item_id - string holding the id of the item to change
    changes - dictionary of column names and their new values
Returns:
    None
```

### `main()`

```text
This function runs a small console menu for adding and editing items. It
asks the user questions, then saves the answers to the inventory file.
It stops when the user types nothing.
Parameters:
    None
Returns:
    None
```

## `src/search.py`

### `top_ids(scores, limit)`

```text
This function picks the best items from a list of scores. Items with a
score of zero are left out. If two items tie, the one that comes first in
the file wins.
Parameters:
    scores - array of numbers, one score for each item
    limit - number of top items to keep
Returns:
    list of item numbers, best first
```

### `search_boolean(query, index)`

```text
This function finds the items that have every word the user typed. It
does not put the items in any order. An item either matches or it does
not.
Parameters:
    query - string holding what the user typed
    index - dictionary made by build_index
Returns:
    list of item numbers that match, in file order
```

### `search_tfidf(query, index, limit=5)`

```text
This function ranks the items with TF-IDF. A word counts more when the
item has it many times and when few other items have it.
Parameters:
    query - string holding what the user typed
    index - dictionary made by build_index
    limit - number of top items to keep
Returns:
    list of item numbers, best match first
```

### `score_bm25(words, index)`

```text
This function gives every item a BM25 score for the given words. It
scores the name, the tags, and the description separately, then adds
them up with the field weights from the config file.
Parameters:
    words - list of word strings to look for
    index - dictionary made by build_index
Returns:
    array of numbers, one score for each item
```

### `search_bm25(query, index, limit=5, use_typo_and_expansion=False)`

```text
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
```

### `search(system, query, index, limit=5)`

```text
This function runs one of the four search systems by name.
Parameters:
    system - string, one of boolean, tfidf, bm25, or bm25_smart
    query - string holding what the user typed
    index - dictionary made by build_index
    limit - number of top items to keep
Returns:
    list of item numbers, best match first
```

### `show_results(rows, label, ids, limit=5)`

```text
This function prints the results on the screen. It prints a title, then
one line for each item with its id, its name, and where it is stored.
Parameters:
    rows - list of item dictionaries from load_inventory
    label - string with the title to print
    ids - list of item numbers to print
    limit - most items to print
Returns:
    None
```

### `main()`

```text
This function runs the console program. It loads the inventory and gets
the search ready, then keeps asking the user for a search. For each
search it prints the results of all four systems so they can be compared.
It stops when the user types nothing.
Parameters:
    None
Returns:
    None
```

## `src/text_utils.py`

### `words_of(text)`

```text
This function takes a piece of text and cuts it into small lowercase
words. It throws away commas, dashes, and other symbols.
Parameters:
    text - string with the text to cut up
Returns:
    list of lowercase word strings
```

### `stem_words(words)`

```text
This function shortens each word to its base form so that words like
nut and nuts look the same to the search.
Parameters:
    words - list of word strings
Returns:
    list of word strings that have been shortened
```

### `clean_query(query)`

```text
This function turns what the user typed into a list of words. It also
removes small words like the and for because they do not help the search.
Parameters:
    query - string holding what the user typed
Returns:
    list of lowercase word strings without the small words
```

## `src/typo.py`

### `fix_typos(words, vocab, cutoff=80)`

```text
This function checks each word to see if it is a real word from the
inventory. If it is not, it looks for the closest real word and swaps it
in, but only if the two words look close enough. This turns cinamon into
cinnamon.
Parameters:
    words - list of word strings to check
    vocab - list of real word strings from the inventory
    cutoff - number from 0 to 100, how close a match has to be
Returns:
    list of word strings with the typos fixed
```

## `evaluation/evaluate.py`

### `read_queries(path)`

```text
This function reads the test query file line by line. Every Query line
starts a new test, and the Expected Output line after it tells us which
item ids are the right answers.
Parameters:
    path - Path or string holding the file name and file type
Returns:
    list of dictionaries, each with the query text and the list of right ids
```

### `ranked_ids(system, query, rows, index)`

```text
This function runs one search system on one query and turns the answer
into a list of item ids, best match first.
Parameters:
    system - string, one of boolean, tfidf, bm25, or bm25_smart
    query - string holding the query
    rows - list of item dictionaries from load_inventory
    index - dictionary made by build_index
Returns:
    list of item id strings, best match first
```

### `evaluate_system(system, queries, rows, index)`

```text
This function runs every test query on one system and averages the
scores over all the queries.
Parameters:
    system - string, one of boolean, tfidf, bm25, or bm25_smart
    queries - list of query dictionaries from read_queries
    rows - list of item dictionaries from load_inventory
    index - dictionary made by build_index
Returns:
    dictionary with the average scores, and a list of the average
    precision for each single query
```

### `main()`

```text
This function runs the test queries on all four systems. It prints the
average Precision@k, Recall@5, MAP, and nDCG@5 for each system, then the
average precision for every single query so we can see where each system
fails.
Parameters:
    None
Returns:
    None
```

## `evaluation/metrics.py`

### `precision_at_k(ranked, relevant, k)`

```text
This function looks at the top k results and counts how many are right.
Then it divides by k. If there are fewer than k results, the empty spots
count as wrong.
Parameters:
    ranked - list of item id strings, best match first
    relevant - list of item id strings that are the right answers
    k - number of top results to look at
Returns:
    number from 0 to 1
```

### `recall_at_k(ranked, relevant, k)`

```text
This function looks at the top k results and counts how many of the
right answers were found. Then it divides by the total number of right
answers.
Parameters:
    ranked - list of item id strings, best match first
    relevant - list of item id strings that are the right answers
    k - number of top results to look at
Returns:
    number from 0 to 1, or 0 if there are no right answers
```

### `average_precision(ranked, relevant)`

```text
This function walks down the results. Each time it finds a right answer,
it checks how good the precision is at that spot. Then it averages those
numbers over all the right answers, so missing answers count as zero.
Parameters:
    ranked - list of item id strings, best match first
    relevant - list of item id strings that are the right answers
Returns:
    number from 0 to 1, or 0 if there are no right answers
```

### `ndcg_at_k(ranked, relevant, k)`

```text
This function scores the top k results, giving more credit to right
answers that show up near the top. It divides by the best score that was
possible, so a perfect ranking gets 1.
Parameters:
    ranked - list of item id strings, best match first
    relevant - list of item id strings that are the right answers
    k - number of top results to look at
Returns:
    number from 0 to 1, or 0 if there are no right answers
```
