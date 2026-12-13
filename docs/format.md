# Trace format v1

Each trace or report must be one UTF-8 JSON object of at most 8 MiB. For large studies, check that the generated report also fits before piping it into the verifier. The tools reject repeated keys and extra fields. The [smallest positive example](../examples/gain.json) contains two states and two tasks.

```json
{
  "schema": 1,
  "baseline": "v1",
  "holdout": ["unseen"],
  "rounds": [{"candidate": "v2", "panel": ["selection"]}],
  "scores": {
    "v1": {"selection": 0, "unseen": 0},
    "v2": {"selection": 1, "unseen": 1}
  }
}
```

This trace accepts v2, records zero returns and yields a holdout gain of one hit. For a counterexample see [cycle.json](../examples/cycle.json).

## Inputs

| Field | Contract |
|---|---|
| `schema` | Integer 1 |
| `baseline` | Initial state ID |
| `holdout` | Nonempty list of task IDs reserved for final comparison |
| `rounds` | Nonempty, ordered array of objects with exactly `candidate` and `panel` |
| `candidate` | Proposed state ID. Reusing an ID means reusing the same state |
| `panel` | Nonempty list of task IDs for the current comparison |
| `scores` | One row per distinct baseline or candidate ID and one integer 0 or 1 per task in each row |

State and task IDs start with an ASCII letter or digit and may also contain dots, underscores or hyphens. Maximum length is 128 characters. IDs are case sensitive. Each task belongs to exactly one panel across all rounds and the holdout. Missing measurements are errors. Never turn a missing value into a zero.

This simple format assumes a complete score matrix. It cannot describe partial observations or multiple stochastic outcomes per state and task. Use it for small, deterministic studies. The full file is loaded into memory.

## Reports

| Field | Meaning |
|---|---|
| `schema` | Report version 1 |
| `input_sha256` | SHA-256 of the exact input file bytes, including whitespace and line endings |
| `steps` | Current and proposed state IDs, paired hit counts, acceptance and return flags in order |
| `endpoint` | Last state held after applying every decision |
| `accepted`, `returns` | Total accepted steps and accepted revisits |
| `holdout` | Task count, baseline hits, final hits and signed difference in hits |

See [the reference report](../examples/expected.json). The verifier compares every field, including JSON types. Exit code 0 means agreement, 1 means a report mismatch and 2 means invalid input or command usage. A negative scientific result can still pass verification.

## Small exhaustive check

Take two states a and b, starting at a, with one distinct task for each of two rounds and one holdout task. The six binary cells give 64 matrices. Three of the four proposal orders mention b. This makes 192 valid cases. In the remaining 64, proposing a twice leaves an unused row for b and validation must fail. The [test suite](../tests/test_replay.py) covers both sets.
