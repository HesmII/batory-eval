# E1 · When a perfect candidate lost a tie

**Exploratory pilot · 14 December 2026 · One paired trial**

Two AI agents proposed programs for a synthetic Boolean task. Both final proposals solved every input. One agent's proposal tied its incumbent on six selection tasks, so the selector kept an older program that missed five of the 22 held-out cases.

The original trial stopped on a syntax error in round 2. All numbers below describe a corrected continuation. The correction and its limitations are documented below.

## Reproduce the result

Run from the [project root](../../README.md) with Python 3.10 or later. No API key, downloads or model calls are needed.

```sh
python -B studies/e1/reproduce.py
python -B -m unittest discover -s tests -p test_e1.py -v
```

The [script](reproduce.py) reproduces the original syntax failure, checks the digest of the [scored programs](programs.json), rebuilds the binary scores and replays both selection histories. It compares all fields with the saved traces and reports, then checks the reports with the paired verifier. A mismatch stops the script. This reproduces scoring from recorded proposals. It cannot regenerate the agents' messages.

## The last round

| Arm | Incumbent vs proposal on round 5 | Decision | Final proposal on holdout | Selected state on holdout |
|---|---|---|---:|---:|
| F · explicit feedback | 6 vs 6 | Keep round 3 | 22/22 | **17/22** |
| C · labels only | 5 vs 6 | Accept round 5 | 22/22 | **22/22** |

The selection rule required a strict increase. In F the incumbent already solved the whole six-task panel. No candidate could beat it there. The outcome illustrates a limit of that panel. It does not show that accepting all ties would help.

## What was measured

The question was whether F would gain at least one holdout hit over the shared baseline **and** finish strictly above C. The baseline solved 13/22. F gained four hits and C gained nine. The exploratory comparison **did not meet the criterion**.

| Round | F local hits | C local hits | F proposal on holdout | C proposal on holdout |
|---|---|---|---:|---:|
| 1 | 4 → 4 | 4 → 3 | 12 | 12 |
| 2 | 4 → 4 | 4 → 4 | 5 | 16 |
| 3 | **2 → 6** | **2 → 5** | 17 | 16 |
| 4 | 4 → 4 | 4 → 4 | 15 | 17 |
| 5 | 6 → 6 | **5 → 6** | 22 | 22 |

Bold local scores indicate acceptance. F accepted 1/5 proposals and C accepted 2/5. Neither selected path revisited a previously held program or accepted a holdout regression. Rejected proposals are included in the table. The holdout was scored only after both proposal sequences had been recorded.

## Design

Two separate Codex contexts inferred a Boolean program over six bits a through f. The target was `((a XOR c) AND (b OR e)) OR (d AND NOT f)`. The agents received labeled examples and the program syntax. They were instructed to work without tools and did not receive the target expression. The coordinator knew the target. Context separation was procedural.

- Order all 64 six-bit strings by ascending SHA-256 of the ASCII prefix `E1:314159:` followed by the six bits. Use the first 12 labeled examples for initialization, the next 30 as five disjoint panels of six, and the final 22 as a shared holdout.
- F generated the starting program for both arms. Each arm proposed one program per round before seeing the current panel. Both received the previous panel's labels before the next proposal. F also received explicit scores and the selected program.
- Programs use postfix notation. A letter pushes one input bit, `!` negates the top bit, and `&`, `|`, `^` combine the last two bits by AND, OR and XOR. A valid program has at most 17 characters and leaves one bit. Index 0 in each array is the baseline. State IDs use the letter p and the first 16 hexadecimal digits of the program's SHA-256 digest.
- The [F trace](F-trace.json) and [C trace](C-trace.json) exclude the 12 initial examples. The [F report](F-report.json) and [C report](C-report.json) preserve the selected path. A separate agent also recomputed the original arithmetic using bitsets in the same environment.

## Correction and limitations

F's raw second proposal was `def!&|fc&a!f&||!&`. At character 17 the final AND needed two operands and only one remained. The strict run stopped. The exploratory continuation dropped only the last operator, scoring `def!&|fc&a!f&||!`. F was told about this correction. No replacement proposal was requested.

The arms had equal proposal and comparison counts. Token use, compute costs, exact model build and sampling settings were not independently measured. F generated the baseline and received the correction message. C could infer scores from labels. These differences and the single paired trial prevent a causal conclusion about feedback. The agents edited task solutions. This study does not demonstrate recursive self-improvement.
