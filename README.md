![Batory Eval — Replay and verify selection decisions](docs/assets/cover.svg)

# Batory Eval

**Audit the decisions behind a score.** Batory Eval reconstructs an ordered series of proposals, flags returns to earlier states and compares the endpoint with a fixed baseline on unseen tasks.

[**Run a replay**](#quick-start) &nbsp;·&nbsp; [**Explore the report**](report.html) &nbsp;·&nbsp; [**Read the studies**](studies/README.md) &nbsp;·&nbsp; [**MIT license**](LICENSE)

[Live report](https://hesmii.github.io/batory-eval/) &nbsp;·&nbsp; [Try the demo](https://hesmii.github.io/batory-eval/demo.html) &nbsp;·&nbsp; [Share feedback](https://github.com/HesmII/batory-eval/issues/new?template=feedback.md)

## Same accuracy, different mistakes

In [E2.1](studies/e21/README.md), two selection rules finished at **99.13%** on the same recorded proposals. Accepting ties missed 33 fewer improvements and accepted 21 more regressions.

| Rule | Final accuracy | Missed gains ↓ | Regressions ↓ | Paired cases |
|:---|---:|---:|---:|---:|
| Require a win | 99.13% | 64 | **31** | 5,400 |
| Accept a tie | 99.13% | **31** | 52 | 5,400 |

These are exploratory results on 30 synthetic Boolean tasks across three splits. The rows describe 900 decisions each. Late rounds often had only one eligible option. [Read the limitations](studies/e21/README.md#limits).

![Strict and tie policies converge after five rounds. Accepting ties misses fewer gains but accepts more regressions.](docs/assets/comparison.png)

### Explore offline

Download either HTML file and open it in your browser. Both contain their own data and work without a server.

| File | What you can do |
|---|---|
| [**Interactive report**](report.html) | Compare five policies by group and seed. Follow accuracy across five rounds and inspect costs. |
| [**Step-by-step demo**](demo.html) | Watch two local wins return to the starting point. Switch examples to see a lasting gain. |

## Quick start

Use Python 3.10 or later from the repository root. Both commands run offline with the standard library. No installation or API key is required.

```sh
python -B batory_replay.py examples/cycle.json
python -B verify.py examples/cycle.json examples/expected.json
```

```text
1. alpha 1 vs beta 2 | accept
2. beta 1 vs alpha 2 | accept (return)
Endpoint alpha | accepted 2 | returns 1
Holdout 2/4 -> 2/4 | gain +0
MATCH | input digest, decisions, returns and holdout counts agree
```

Try the [positive example](examples/gain.json) next. The candidate gains one holdout hit and never returns to an earlier state.

```sh
python -B batory_replay.py examples/gain.json
```

## Audit a completed study

1. Export a small [trace](docs/format.md) with one stable ID per state. Reserve disjoint task IDs for each round and the holdout.
2. Run the pipeline below, substituting your file in both positions. The first command generates a report. The second checks it using a different calculation.
3. Read the endpoint, return count and holdout gain together. A return to a state other than the baseline can still leave a positive gain.

```sh
python -B batory_replay.py examples/cycle.json --json | python -B verify.py examples/cycle.json -
```

The replay sums binary scores. The verifier counts paired wins and losses. Both share the same input parser. The report includes a SHA-256 digest of the original file bytes.

**What MATCH means.** The calculations agree with the supplied trace. They cannot establish that the holdout stayed unseen during selection, that the data are authentic or that a measured gain generalizes. Both examples are synthetic.

## Research archive

| Study | Finding |
|---|---|
| [E1 · A perfect candidate lost a tie](studies/e1/README.md) | A 6–6 tie hid a gain of five holdout hits. The original run stopped on a syntax error. The continuation was exploratory. |
| [E2 · A ceiling effect](studies/e2/README.md) | The initial programs already solved 29 of 30 functions exactly. |
| [E3 · Policy replay](studies/e2/README.md#policy-replay) | Four methods reached the same endpoint at different costs. |
| [E2.1 · A harder comparison](studies/e21/README.md) | Accepting ties improved intermediate scores, with no advantage after round five. |

Reproduce the recorded decisions and run the test suite from the repository root.

```sh
python -B studies/e1/reproduce.py
python -B studies/reproduce.py
python -B -m unittest discover -s tests -v
```

[Scoring protocol](docs/protocol.md) · [Study methods](studies/README.md) · [Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Test workflow](.github/workflows/tests.yml)
