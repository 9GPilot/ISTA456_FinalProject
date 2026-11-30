from search import load, build, boolean, bm25

KS = [1, 3, 5]
SYSTEMS = ["boolean", "bm25"]


def read_queries(path="queries_basic.md"):
    """
    This function reads the test query file line by line. Every Query line
    starts a new test, and the Expected Output line after it tells us which
    item ids are the right answers.
    Parameters:
        path - string holding the file name and file type
    Returns:
        list of dictionaries, each with the query text and the list of right ids
    """
    queries = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("Query:"):
                queries.append({"text": line[6:].strip(), "relevant": []})
            elif line.startswith("Expected Output:"):
                queries[-1]["relevant"] = [x.strip() for x in line[16:].split(",")]
    return queries


def run(system, q, rows, index):
    """
    This function runs one search system on one query and turns the answer
    into a list of item ids, best match first.
    Parameters:
        system - string, either boolean or bm25
        q - string holding the query
        rows - list of item dictionaries from the load function
        index - dictionary made by the build function
    Returns:
        list of item id strings, best match first
    """
    if system == "boolean":
        found = boolean(q, index)
    else:
        found = bm25(q, index, k=len(rows))
    return [rows[i]["item_id"] for i in found]


def precision_at_k(ranked, relevant, k):
    """
    This function looks at the top k results and counts how many are right.
    Then it divides by k. If there are fewer than k results, the empty spots
    count as wrong.
    Parameters:
        ranked - list of item id strings, best match first
        relevant - list of item id strings that are the right answers
        k - number of top results to look at
    Returns:
        number from 0 to 1
    """
    hits = 0
    for item in ranked[:k]:
        if item in relevant:
            hits += 1
    return hits / k


def average_precision(ranked, relevant):
    """
    This function walks down the results. Each time it finds a right answer,
    it checks how good the precision is at that spot. Then it averages those
    numbers over all the right answers, so missing answers count as zero.
    Parameters:
        ranked - list of item id strings, best match first
        relevant - list of item id strings that are the right answers
    Returns:
        number from 0 to 1
    """
    hits = 0
    total = 0
    for rank, item in enumerate(ranked, 1):
        if item in relevant:
            hits += 1
            total += hits / rank
    return total / len(relevant)


def main():
    """
    This function runs the test queries on boolean and bm25. It prints the
    average Precision@k and the MAP for each system, then the average
    precision for every single query so we can see where each system fails.
    Parameters:
        None
    Returns:
        None
    """
    rows = load()
    index = build(rows)
    queries = read_queries()
    ap = {"boolean": [], "bm25": []}
    print(f"{len(rows)} items, {len(queries)} queries\n")
    print("system   " + "  ".join([f"P@{k}" for k in KS]) + "   MAP")
    for system in SYSTEMS:
        pk = {k: 0 for k in KS}
        for q in queries:
            ranked = run(system, q["text"], rows, index)
            ap[system].append(average_precision(ranked, q["relevant"]))
            for k in KS:
                pk[k] += precision_at_k(ranked, q["relevant"], k) / len(queries)
        cells = "  ".join([f"{pk[k]:.2f}" for k in KS])
        print(f"{system:<8} {cells}   {sum(ap[system]) / len(queries):.2f}")
    print("\nAverage precision per query")
    print(f"{'query':<26} boolean  bm25")
    for i, q in enumerate(queries):
        print(f"{q['text']:<26} {ap['boolean'][i]:.2f}     {ap['bm25'][i]:.2f}")


main()