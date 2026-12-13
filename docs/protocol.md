# Replay protocol · version 1

## Question

Does every sequence of strictly positive local steps yield a positive final gain over the starting state on a common, disjoint panel? One valid counterexample refutes this universal claim.

The bundled case is a constructed counterexample. It makes no claim about how frequently this happens in real systems.

## Fixed design

- Unit of analysis — one ordered trace with deterministic binary outcomes.
- The initial state is the baseline. Compare the candidate and the current state on exactly the same round panel. Accept only if the candidate has more hits. Keep the current state on ties and losses.
- A return occurs when an accepted state ID has already been held, including the starting baseline. A rejected proposal is never a return.
- Score the baseline and final state on the same holdout after selection. The measure is final hits minus baseline hits. Report a positive, flat or negative change. A positive change alone cannot establish generalization.
- The fixture uses no random draws, fitting, retries or network calls. Budget for its single trace is two candidate comparisons across six selection tasks, then one comparison across four holdout tasks. There is no search over cutoffs.

## Expected counterexample

| Round | Current | Candidate | Hits | Decision |
|---|---|---|---|---|
| 1 | alpha | beta | 1 → 2 of 3 | accept |
| 2 | beta | alpha | 1 → 2 of 3 | accept, return to alpha |

The endpoint is alpha. Both holdout scores must equal 2 of 4. Two local wins coexist with zero final gain. The universal claim fails in this example. The example is a regression fixture with a known answer, not an empirical discovery.

## Acceptance checks

The replay must match [the expected report](../examples/expected.json) field for field. A second scoring implementation must agree, reject a changed result and detect a changed input digest. Invalid or overlapping task IDs must stop the run. There is no adjustment of the fixture in response to a failed test.

## Interpretation limits

An ID can hide a changed state, and two names can denote one state. Prefer IDs derived from immutable state snapshots. Different task IDs can still refer to duplicated content. A single input file cannot enforce blinding or prove the holdout was never consulted. Keep evaluation data separate during actual selection and export a trace only after the study is closed. Freeze your own criteria and budget before collecting measurements.
