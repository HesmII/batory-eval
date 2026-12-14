# Selection studies

**How much does a selection rule change the result when all proposals stay fixed?**

| Study | What to look for | Inputs |
|---|---|---|
| [E1 · A perfect candidate lost a tie](e1/README.md) | The last proposal and the chosen endpoint can disagree. The strict run was incomplete. | [Programs](e1/programs.json) |
| [E2 · A ceiling effect](e2/README.md) | The starting programs solved 29 of 30 functions exactly. | [Proposals](e2/proposals.json) |
| [E3 · Five policies](e2/README.md#policy-replay) | E3 reuses E2 proposals to compare five rules. | [Scores](results.json) |
| [E2.1 · The same endpoint, different mistakes](e21/README.md) | A harder follow-up across three task splits exposes a trade-off. | [Choices](e21/choices.json) |

## Reproduce the studies

From the repository root, run both commands with Python 3.10 or later. They need no credentials, package installs or network calls.

```sh
python -B studies/e1/reproduce.py
python -B studies/reproduce.py
```

The first command checks E1 including the disclosed correction. The second reconstructs E2, E3 and E2.1, cross-checks each strict trajectory with both CLI scoring paths and compares the aggregates with [the saved results](results.json). A mismatch exits with an error. Download [report.html](../report.html) to view the same aggregates offline.

The data files contain recorded agent outputs on synthetic tasks. They omit conversation transcripts, account details and private workspace paths. These scripts replay decisions from saved outputs. A new model run might produce different proposals.

## Policy definitions

| Policy | Accept when | Paired cases |
|---|---|---|
| Strict | More primary hits | One panel |
| Accept ties | At least as many primary hits | One panel |
| Extra panel | A primary win or, after a tie, a reserve win | One or two panels |
| Two panels | More hits on the two panels combined | Two panels |
| Sign test | Exact one-sided binomial tail on discordant cases is at most 0.10 | Two panels |

The sign test is a decision heuristic. Its threshold does not correct for repeated comparisons. In every method, a switch changes program identity. A return is a switch back to a previously held program. Re-accepting the current program is neither.

**Missed gain** counts a rejected proposal that beats its incumbent on the fixed holdout. **Regression** counts an accepted proposal that scores lower there. Holdout information was evaluated after proposal lock and never used to break a tie. The same missed opportunity can be counted in different rounds.

**One paired case** scores two states on one input, even when both states are identical. These costs exclude generating candidates, model calls, verification and diagnostic holdout scoring. No claim about token use, billing or elapsed-time savings follows from the case counts.

## Evidence and uncertainty

F received explicit feedback. C was the control. Only strict selection informed later feedback. The alternative policies are counterfactual replays of the recorded sequence. The design measures selection under fixed proposals and cannot show how an agent would adapt to a different live policy.

For the equal-cost comparison, subtract strict endpoint accuracy from the tie policy's accuracy. Average over arms and splits within each of 30 tasks, then resample the tasks 10,000 times with replacement. The 95% descriptive interval takes sorted positions 249 and 9,749, counting from zero. For both studies each paired difference was zero. This does not prove equivalence outside the observed tasks.

The original arithmetic was independently recalculated in separate agent contexts. Both contexts used the same environment. The two scoring paths in this repository share their input parser. The experiments have not been independently replicated by another research group.
