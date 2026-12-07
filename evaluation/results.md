# Evaluation Results

Run from the repository root:

```
python -m evaluation.evaluate
```

Output (15 test queries from `queries/test_queries.md`, 112 items):

```text
112 items, 15 queries

system                 P@1     P@3     P@5     R@5     MAP  nDCG@5
Boolean               0.67    0.60    0.55    0.58    0.70    0.71
TF-IDF                0.73    0.62    0.55    0.58    0.72    0.73
BM25                  0.67    0.62    0.55    0.58    0.69    0.71
BM25+typo+expand      0.93    0.87    0.71    0.85    0.97    0.98

Average precision per query
query                          Boolean      TF-IDF        BM25  BM25+typo+
almonds                           1.00        1.00        1.00        1.00
cereal                            1.00        1.00        1.00        1.00
cereel                            0.00        0.00        0.00        1.00
drill                             1.00        1.00        0.58        0.58
cinamon                           0.00        0.00        0.00        1.00
noodles                           0.89        0.80        0.80        0.95
nuts                              1.00        1.00        1.00        1.00
baking                            1.00        1.00        1.00        1.00
something for breakfast           1.00        1.00        1.00        1.00
sweet stuff                       1.00        1.00        0.97        0.99
power tool                        1.00        1.00        1.00        1.00
wrench                            1.00        1.00        1.00        1.00
tape                              0.64        1.00        1.00        1.00
drink                             0.00        0.00        0.00        1.00
dessert                           0.00        0.00        0.00        1.00
```

## What this Stuff means 

- **P@k** is the share of the top k results that are right. A query with only one right answer (like "almonds") can score at most 0.33 on P@3, so the P@k numbers are low even for good systems.
- **R@5** is the share of all right answers found in the top 5. Queries with more than 5 right answers (like "baking") cannot reach 1.0.
- **MAP** is the mean of the average precision over all queries. **nDCG@5** gives extra credit for right answers near the top.
- Relevance is yes or no. The right answers were written by the project author from the item tags.

## be careful ⬇︎

- BM25+typo+expand scores much higher mainly because of the four queries that need typo repair or expansion ("cereel", "cinamon", "drink", "dessert"). The synonym map (`src/expand.py`) was written by the author while looking at these same queries, so the score is optimistic. A fair test needs new queries that were not used to build the map.
- BM25 ranks "Drill Bit Set" above the real drills for the query "drill" (average precision 0.58). TF-IDF and Boolean do not have this problem on this data. BM25 prefers short text, and the bit set has a shorter name.
- There is no tuning set and no held-out set yet, and only one person labeled the answers.
