from evaluation.metrics import (average_precision, ndcg_at_k, precision_at_k,
                                recall_at_k)
from src.config import DATA_PATH, QUERIES_PATH, SYSTEMS, SYSTEM_NAMES
from src.index import build_index, load_inventory
from src.search import search

KS = [1, 3, 5]


def read_queries(path):
    """
    This function reads the test query file line by line. Every Query line
    starts a new test, and the Expected Output line after it tells us which
    item ids are the right answers.
    Parameters:
        path - Path or string holding the file name and file type
    Returns:
        list of dictionaries, each with the query text and the list of right ids
    """
    queries = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("Query:"):
                queries.append({"text": line[6:].strip(), "relevant": []})
            elif line.startswith("Expected Output:"):
                if not queries:
                    raise ValueError("Found an Expected Output line before any Query line")
                queries[-1]["relevant"] = [x.strip() for x in line[16:].split(",")]
    return queries


def ranked_ids(system, query, rows, index):
    """
    This function runs one search system on one query and turns the answer
    into a list of item ids, best match first.
    Parameters:
        system - string, one of boolean, tfidf, bm25, or bm25_smart
        query - string holding the query
        rows - list of item dictionaries from load_inventory
        index - dictionary made by build_index
    Returns:
        list of item id strings, best match first
    """
    found = search(system, query, index, limit=len(rows))
    return [rows[i]["item_id"] for i in found]


def evaluate_system(system, queries, rows, index):
    """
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
    """
    totals = {"P@1": 0, "P@3": 0, "P@5": 0, "R@5": 0, "nDCG@5": 0}
    ap_list = []
    for q in queries:
        ranked = ranked_ids(system, q["text"], rows, index)
        rel = q["relevant"]
        for k in KS:
            totals[f"P@{k}"] += precision_at_k(ranked, rel, k)
        totals["R@5"] += recall_at_k(ranked, rel, 5)
        totals["nDCG@5"] += ndcg_at_k(ranked, rel, 5)
        ap_list.append(average_precision(ranked, rel))
    scores = {name: total / len(queries) for name, total in totals.items()}
    scores["MAP"] = sum(ap_list) / len(queries)
    return {"scores": scores, "ap": ap_list}


def main():
    """
    This function runs the test queries on all four systems. It prints the
    average Precision@k, Recall@5, MAP, and nDCG@5 for each system, then the
    average precision for every single query so we can see where each system
    fails.
    Parameters:
        None
    Returns:
        None
    """
    rows = load_inventory(DATA_PATH)
    index = build_index(rows)
    queries = read_queries(QUERIES_PATH)
    results = {s: evaluate_system(s, queries, rows, index) for s in SYSTEMS}

    columns = ["P@1", "P@3", "P@5", "R@5", "MAP", "nDCG@5"]
    print(f"{len(rows)} items, {len(queries)} queries\n")
    print(f"{'system':<18}" + "".join([f"{c:>8}" for c in columns]))
    for s in SYSTEMS:
        cells = "".join([f"{results[s]['scores'][c]:>8.2f}" for c in columns])
        print(f"{SYSTEM_NAMES[s]:<18}" + cells)

    print("\nAverage precision per query")
    print(f"{'query':<26}" + "".join([f"{SYSTEM_NAMES[s][:10]:>12}" for s in SYSTEMS]))
    for i, q in enumerate(queries):
        cells = "".join([f"{results[s]['ap'][i]:>12.2f}" for s in SYSTEMS])
        print(f"{q['text']:<26}" + cells)


if __name__ == "__main__":
    main()
