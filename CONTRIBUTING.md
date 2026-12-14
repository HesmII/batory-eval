# Contributing to Batory Replay

Start with the [example](README.md) and the [protocol](docs/protocol.md). The most useful feedback is a small trace that exposes an ambiguous decision or an inconsistency between the two calculations.

For a reproducible report include the Python version, exact command, synthetic input, expected output and observed output. Remove private names, paths, credentials and unpublished measurements. Use the [security guidance](SECURITY.md) for sensitive reports.

For changes to scoring, include a hand-calculated counterexample and tests. Keep the two scoring paths separate. A change to the meaning of an accepted step, return or gain needs a new protocol version. Preserve old reference cases, including negative results.

Run the suite from the package root before sharing a change. For a new study, document the hypothesis, data split, selection rule and resource budget before collecting proposals. Include rejected proposals and any corrections. Keep raw conversation history and personal identifiers out of the dataset. The [study index](studies/README.md) documents the current measurements.

```sh
python -B -m unittest discover -s tests -v
```

For a pull request, describe the decision or measurement that changes and which tests cover it. Use synthetic data for new examples. By submitting code, you agree to share your contribution under the project's [MIT license](LICENSE).
