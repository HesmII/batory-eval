# Batory Replay

**Two wins. One return. Zero final gain.**

Batory Replay checks whether a sequence of accepted changes improves on its starting point. Feed it a JSON file of binary task scores. It reconstructs the decisions, flags returns to earlier states and compares the endpoint with a fixed baseline on the same held-out tasks.

[Interactive demo](demo.html) · [Quick start](#quick-start) · [Trace format](docs/format.md) · [Evaluation protocol](docs/protocol.md) · [MIT license](LICENSE)

## Explore both outcomes

Download [demo.html](demo.html) and open it locally in a browser. Select **Cycle** and press **Replay** to step through each comparison. Switch to **Positive gain** to see how a win can persist on new tasks. Both traces are built into the file and work offline.

## Why count returns?

In the [cycle example](examples/cycle.json), each round uses a different set of tasks. Both changes win locally.

| Comparison | Current state | Challenger | Outcome |
|---|---|---|---|
| Round 1 | alpha · 1/3 | beta · 2/3 | Switch to beta |
| Round 2 | beta · 1/3 | alpha · 2/3 | Return to alpha |
| Fixed holdout | initial alpha · 2/4 | final alpha · 2/4 | **Gain of 0** |

The accepted changes lead back to the starting state. Counting acceptances alone would miss this.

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

## Case study · A perfect candidate lost a tie

In [E1](studies/e1/README.md), two AI agents proposed short programs on a synthetic task. Both last proposals solved all 64 inputs. One was discarded after a 6–6 tie, leaving the selected program at 17/22 on a separate holdout. The other reached 22/22. The original run stopped on a syntax error. These numbers come from the corrected exploratory continuation.

Replay the saved proposals offline, including the rejected ones.

```sh
python -B studies/e1/reproduce.py
```

## Tests

```sh
python -B -m unittest discover -s tests -v
```

The suite checks the published examples, ties, losses, cycles, panel overlap, duplicate keys and altered reports. It compares both scoring methods on all 192 valid cases in a [small two-state design](docs/format.md#small-exhaustive-check).

[Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security and privacy](SECURITY.md) · [Test workflow](.github/workflows/tests.yml)
