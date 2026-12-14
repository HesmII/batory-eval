# E2.1 · The same endpoint, different mistakes

**30 functions · 3 splits · 2 groups · 900 decisions per policy**

Should a selector accept a proposal when it ties the current program? In this batch, accepting ties missed 33 fewer improvements. It also accepted 21 more regressions. Both policies finished with the same program in all 180 trajectories.

[Interactive report](../../report.html) · [Recorded choices](choices.json) · [Scoring code](../reproduce.py) · [All results](../results.json)

## A tie that hid 31 additional hits

On task `adch`, seed 211, round 2, group F, both programs solved all six selection cases. The incumbent scored 97/128 on the holdout. The rejected challenger scored 128/128. Strict selection later recovered the perfect score. This is why a missed opportunity during a round need not reduce final accuracy.

## Results

| Policy | Final accuracy | Missed gains | Accepted regressions | Switches | Returns | Paired cases |
|---|---:|---:|---:|---:|---:|---:|
| Strict | 99.13% | 64 | 31 | 293 | 0 | 5,400 |
| Accept ties | 99.13% | 31 | 52 | 327 | 2 | 5,400 |
| Extra panel | 99.13% | 45 | 37 | 302 | 0 | 8,622 |
| Two panels | 99.13% | 49 | 36 | 297 | 0 | 10,800 |
| Sign test | 95.79% | 208 | 6 | 206 | 0 | 10,800 |

Each of the 30 functions contributes three splits and two groups, each scored on 128 held-out inputs. The denominator of 23,040 counts repeated observations. The analysis unit is the function. Policies can reach different incumbents, so their individual errors do not necessarily refer to the same decision.

Strict selection produced 59 ties between different programs. In 31 cases the proposal scored higher on the holdout, in 26 it scored lower and in two it matched the incumbent. Another 464 comparisons were identical programs.

## Predefined checks

| Question | Observed | Outcome |
|---|---|---|
| Did initial accuracy land in 40–70%? | 12,586/23,040 · 54.63% | Yes |
| Were at least 30% of strict comparisons distinct, with at least 30 distinct ties? | 436/900 · 48.44%, with 59 ties | Yes |
| Did F miss improvements on ties for at least three functions in two or more splits each? | 1/30 | No |
| Did accepting ties beat strict selection with a positive lower 95% bootstrap bound? | 0 points, interval [0, 0] | No |

F missed at least one improvement on a tie for 11 functions. Only `adch` repeated across splits. C recorded 12 functions and three repeats. F was the predefined primary group.

| Seed | Baseline hits | Strict final hits | Functions with a missed tie gain in F | In C |
|---|---:|---:|---:|---:|
| 211 | 4,204/7,680 | 7,578/7,680 | 3 | 5 |
| 307 | 4,076/7,680 | 7,620/7,680 | 6 | 6 |
| 419 | 4,306/7,680 | 7,642/7,680 | 3 | 4 |

The strict endpoints scored 11,520/11,520 for F and 11,320/11,520 for C. These contexts share tasks and data. A causal effect of explicit feedback cannot be isolated here.

## How to reconstruct the choices

1. A four-letter code such as `adch` means a XOR d XOR (c AND h). Use two disjoint ordered pairs of bit positions from a–h, with the smaller letter first within each pair. The 420 functions have different truth tables.
2. Sort ascending by the SHA-256 hex digest of each ASCII key. Take 30 codes with the smallest ranks under `E21/target/{code}`. For each seed, order them by `E21/{seed}/order/{code}` and the eight-bit inputs by `E21/{seed}/input/{bits}`.
3. Use the first 14 inputs for demonstrations. Use the next 16 as unlabeled probes, the next 30 as five primary panels of six, the next 30 as five reserves and the next 128 as a holdout. Leave 38 unused. Splits can overlap across seeds.
4. For rounds 0–5 retain programs matching the first 4 + 2 × round demonstration labels. Sort by `E21/{seed}/{row}/{round}/{code}` using zero-based rows within each split. The first fit in round 0 is the baseline. Offer up to four programs in later rounds.
5. The agents saw the codes, fit count, baseline and each option's mean agreement with all current fits across the probe inputs, scaled by 1,000 and rounded down. F also saw prior strict comparisons. The recorded zero-based choices are enough to rebuild the selected proposals without regenerating the probe hints. Each round concatenates 30 digits per seed in order 211, 307, 419. Ignore whitespace. All 900 indices were valid.

## Limits

This design tests candidate selection. E2 instead asked the agents to write the programs. At initialization there were 14–50 exact fits per position. By the last round, 74 of 90 rows per group allowed only one option. Across all rounds 372 of 900 choices were forced. This ceiling can erase earlier differences. For example, after round two, accepting ties led strict selection by 315 hits. This intermediate comparison was exploratory.

Only the strict policy supplied live feedback. The other four replay the same proposals. The seeds control data splits and ordering, not model randomness. All tasks are synthetic. Read the [shared methodology](../README.md) before interpreting costs or uncertainty.
