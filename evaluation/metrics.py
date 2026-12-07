import math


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


def recall_at_k(ranked, relevant, k):
    """
    This function looks at the top k results and counts how many of the
    right answers were found. Then it divides by the total number of right
    answers.
    Parameters:
        ranked - list of item id strings, best match first
        relevant - list of item id strings that are the right answers
        k - number of top results to look at
    Returns:
        number from 0 to 1, or 0 if there are no right answers
    """
    if not relevant:
        return 0.0
    hits = 0
    for item in ranked[:k]:
        if item in relevant:
            hits += 1
    return hits / len(relevant)


def average_precision(ranked, relevant):
    """
    This function walks down the results. Each time it finds a right answer,
    it checks how good the precision is at that spot. Then it averages those
    numbers over all the right answers, so missing answers count as zero.
    Parameters:
        ranked - list of item id strings, best match first
        relevant - list of item id strings that are the right answers
    Returns:
        number from 0 to 1, or 0 if there are no right answers
    """
    if not relevant:
        return 0.0
    hits = 0
    total = 0
    for rank, item in enumerate(ranked, 1):
        if item in relevant:
            hits += 1
            total += hits / rank  # precision at this spot
    return total / len(relevant)


def ndcg_at_k(ranked, relevant, k):
    """
    This function scores the top k results, giving more credit to right
    answers that show up near the top. It divides by the best score that was
    possible, so a perfect ranking gets 1.
    Parameters:
        ranked - list of item id strings, best match first
        relevant - list of item id strings that are the right answers
        k - number of top results to look at
    Returns:
        number from 0 to 1, or 0 if there are no right answers
    """
    if not relevant:
        return 0.0
    dcg = 0
    for rank, item in enumerate(ranked[:k], 1):
        if item in relevant:
            dcg += 1 / math.log2(rank + 1)
    best = 0
    for rank in range(1, min(k, len(relevant)) + 1):
        best += 1 / math.log2(rank + 1)
    return dcg / best
