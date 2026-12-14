# E2 & E3 · When the baseline solves almost everything

**30 Boolean tasks · 2 groups · 5 rounds · 1 split**

In E2, two Codex contexts proposed small programs. Each started with the same 30 solutions. Twenty-nine already matched the target on every possible input. Only two of 300 strict decisions compared different programs.

E3 replayed those proposals under five policies. Four reached 100% accuracy. The near-perfect start left almost no room to tell the policies apart.

[Analysis code](../reproduce.py) · [Recorded proposals](proposals.json) · [Policy definitions](../README.md) · [Harder follow-up](../e21/README.md)

## E2 · What changed?

The feedback group F generated the shared baseline. Control C received that baseline. Both saw the same labeled examples, including preceding panels after each of rounds 1–4. Only F received explicit previous scores and selected states.

| Strict selection | F | C |
|---|---:|---:|
| Initial holdout | 415/420 | 415/420 |
| Final holdout | 420/420 | 420/420 |
| Proposals different from the incumbent | 1/150 | 1/150 |
| Ties between different programs | 0 | 0 |
| Missed improvements on ties | 0 | 0 |

Both corrected task 25 from OR(d,e) to OR(b,e), raising its holdout score from 9/14 to 14/14. C switched in round 1 and F in round 2.

We looked for missed gains on ties in at least three F tasks. We observed zero. The descriptive Wilson interval for the proportion of tasks with that event was 0–11.35% for each group. With zero ties between different programs, the conditional risk of missing an improvement in such a tie is undefined.

## Policy replay

| Policy | Final hits across both groups | Paired cases | Actual switches |
|---|---:|---:|---:|
| Strict | 840/840 | 1,200 | 2 |
| Accept ties | 840/840 | 1,200 | 2 |
| Extra panel | 840/840 | 2,392 | 2 |
| Two panels | 840/840 | 2,400 | 2 |
| Sign test | 830/840 | 2,400 | 0 |

The primary equal-cost comparison required a positive mean difference for accepting ties over strict selection. All 30 paired differences were zero. Identical proposals account for 298 strict ties. An extra panel on every tie spent almost twice the number of paired cases for the same final result.

The sign test kept the original state throughout. The correct proposal improved at most three of eight cases with no losses. Its smallest one-sided probability was 1/8, above the 0.10 cutoff.

## Reconstruct the tasks

Each three-character code selects two of six input bits a–f. The suffix x, a or o denotes XOR, AND or OR. Rank the 15 alphabetically ordered bit pairs by the SHA-256 digest of ASCII `E23:142:` followed by the operator and pair. Keep ten per operator. Sort all 30 codes using the same prefix followed by `order` and the code.

Order the 64 six-bit strings by hashing the prefix and each string. Use the first 10 for initial labels, 20 for five primary panels of four, 20 for matching reserves and 14 for the holdout. Each string in the [data file](proposals.json) gives one program per task in that order. The baseline appears once. No syntax repairs were needed.

A post hoc check found that the first ten labels uniquely identified 29 targets among the 45 allowable programs. The next four labels identified all 30. This motivated the larger search space in E2.1.
