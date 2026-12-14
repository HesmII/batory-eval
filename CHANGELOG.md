# Release notes

## 0.2.0 · Winter 2026 · Release candidate

- Explore [the offline report](report.html) and compare five decision rules across groups and data splits.
- Rebuild E2, E3 and E2.1 from [recorded choices](studies/README.md) with one Python command. The new tests compare the console output data and browser snapshot against a common reference.
- See how 31 and 52 accepted regressions can lead to the same final holdout accuracy.
- Keep the existing command-line interface, trace schema and frozen cycle examples unchanged.

## 0.1.0 · Earlier review draft

Batory Replay reconstructs an ordered selection trace and measures whether local wins led to a better endpoint.

- Replay strict binary comparisons and flag accepted returns to earlier states.
- Score the baseline and endpoint on a shared holdout. Verify the input digest, decisions and gain with a separate paired calculation.
- Explore two synthetic traces in the [offline demo](demo.html). Open the downloaded HTML file locally, select an example and use Replay to step through it.
- Run the [quick start](README.md#quick-start) or export a [version 1 trace](docs/format.md).
- Each input is limited to 8 MiB. The reader rejects duplicate keys, overlapping tasks and nonstandard JSON constants.

### Scope

The verifier shares the replay parser. Passing verification establishes consistency with supplied measurements. A valid trace alone cannot establish generalization, data provenance or an improvement in the ability to learn.

The offline demo uses two constructed examples. The separate [E1 case study](studies/e1/README.md) includes recorded AI proposals on a synthetic task, the disclosed syntax correction and an offline reproduction script.
