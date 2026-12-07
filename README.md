# PantryFinder: Ranked and Expanded Search for a Household Inventory

PantryFinder is a small Python search tool for a home inventory. You type a word or a phrase, and it gives you a ranked list of items with the room and shelf where each one is stored. It was built for ISTA 456/556 (Text Retrieval and Web Search).

**Author:** Alex Myers

## The idea

Writing every item and its shelf in a CSV file does not help if you still have to read it row by row. This project adds a search engine on top of the CSV. It compares four ways of searching to answer one question: **which retrieval method best helps a person find an item when they use vague or misspelled words?**

- Searching "drill" should return the drills you own.
- Searching "cereal" should return every cereal.
- Searching "cinamon" (a typo) or "drink" (a word that is not in the data) should still work.

## Features

- **Four search systems** that you can compare side by side: Boolean, TF-IDF, BM25, and BM25 with typo repair and query expansion.
- **Inverted index** built from the name, tags, and description columns.
- **Field weights:** a match in the name counts 3 times, in the tags 2 times, and in the description 1 time.
- **Stemming** (Porter) so "nut" and "nuts" match.
- **Typo repair** with the `rapidfuzz` library.
- **Query expansion** with a small hand-made synonym map. Added words count half as much as the typed words.
- **Evaluation script** that reports Precision@k, Recall@5, MAP, and nDCG@5 on a set of labeled test queries.
- **Inventory editor** to add new items and change existing ones.

## Install

You need Python 3.9 or newer.

```bash
git clone REPOURLHERE
cd PantryFinder
pip install -r requirements.txt
```

## Usage

Run every command from the repository root (the folder that holds this README).

**Search the inventory** (type a blank line to quit):

```bash
python -m src.search
```

Sample session (the output is shortened here):

```
search> cinamon
Boolean
TF-IDF
BM25
BM25+typo+expand
  P012 Ground Cinnamon -> Pantry, Shelf 4
search> drill
Boolean
  G001 DeWalt 20V Cordless Drill -> Garage, Workbench Shelf 1
  G002 Black+Decker Corded Drill -> Garage, Workbench Shelf 1
  G003 Drill Bit Set -> Garage, Workbench Shelf 2
TF-IDF
  G001 DeWalt 20V Cordless Drill -> Garage, Workbench Shelf 1
  ...
```

**Run the evaluation:**

```bash
python -m evaluation.evaluate
```

**Add or edit items** (the editor checks the rules in the tagging guide):

```bash
python -m src.inventory_editor
```

## Results

15 test queries over 112 items (full output, including a score for every query, is in `evaluation/results.md`):

| System | P@1 | P@3 | P@5 | R@5 | MAP | nDCG@5 |
|---|---|---|---|---|---|---|
| Boolean | 0.67 | 0.60 | 0.55 | 0.58 | 0.70 | 0.71 |
| TF-IDF | 0.73 | 0.62 | 0.55 | 0.58 | 0.72 | 0.73 |
| BM25 | 0.67 | 0.62 | 0.55 | 0.58 | 0.69 | 0.71 |
| BM25+typo+expand | 0.93 | 0.87 | 0.71 | 0.85 | 0.97 | 0.98 |

The first three systems are close to each other. The big jump for BM25+typo+expand comes from the four queries that need typo repair or expansion. Please read the limits below before trusting that number.

## Project structure
I USED A WEB TOOL TO MAKE THIS FILE GRAPHIC!! 
```
PantryFinder/
├── README.md
├── requirements.txt
├── data/
│   ├── inventory.csv         the 112 example items
│   ├── tagging_guide.md      rules for writing tags and other columns
│   └── DATA.md               description of every column
├── queries/
│   └── test_queries.md       15 test queries with the right answers
├── src/
│   ├── config.py             paths, field weights, BM25 numbers, stop words
│   ├── text_utils.py         cut text into words, stemming, clean a query
│   ├── index.py              load the CSV, build the inverted index and BM25 tools
│   ├── search.py             Boolean, TF-IDF, BM25 search and the console program
│   ├── typo.py               typo repair
│   ├── expand.py             synonym map and query expansion
│   └── inventory_editor.py   add and edit items
├── evaluation/
│   ├── metrics.py            Precision@k, Recall@k, average precision, nDCG@k
│   ├── evaluate.py           runs the test queries on all four systems
│   └── results.md            saved results
└── docs/
    └── API.md                every function with its docstring
```

## How it works

1. `load_inventory` reads the CSV file. `build_index` builds an inverted index, which maps each stemmed word to the items that contain it, and one BM25 tool for each of the name, tags, and description columns.
2. When you type a query, `clean_query` lowercases it and removes small words like "the" and "for". The remaining words are stemmed.
3. **Boolean** returns the items that contain every query word, with no ranking. **TF-IDF** ranks items so that words that are rare in the inventory count more. **BM25** scores each column separately and adds the scores with the field weights.
4. **BM25+typo+expand** first replaces unknown words with the closest real word (so "cinamon" becomes "cinnamon"), then adds related words from the synonym map (so "drink" also looks for "beverage", "coffee", and "tea"). The added words count half.

Settings such as the field weights, the BM25 numbers `k1` and `b`, and the expansion weight are all in `src/config.py`. A full list of functions is in `docs/API.md`.

## Known limits

- **The data is example data.** The 112 items were written for this project and are not a real household.
- **The test set is small and not independent.** There are 15 queries. I the author choose the right answers, using the item tags, so the labels may be too easy.
- **The BM25+typo+expand score is optimistic.** The synonym map was written while looking at these same test queries, and there is no separate tuning set or held-out set. New queries are needed for a fair test.
- **BM25 ranks "Drill Bit Set" above the real drills** for the query "drill" (average precision 0.58), because BM25 prefers shorter text. TF-IDF and Boolean do not have this problem on this data. Tuning `BM25_B` and the field weights in `src/config.py` is the next thing to try.
- **Typo repair handles one word at a time** and only when the typo is close to a real word (80 or higher on a 0 to 100 scale).
- **Boolean search needs every word to match**, so longer queries return nothing.

## Future work

- Replace the example data with a real inventory and add more rooms.
- Add more test queries, labeled by a second person, and split them into a tuning set and a held-out set.
- Tune the field weights and BM25 numbers, and study the results by query type.
- Try semantic (embedding) search and a simple web interface.
