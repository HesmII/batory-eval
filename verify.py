"""Check a saved replay report by counting paired wins and losses."""
import argparse
from collections import Counter
import json
import sys

from trace_format import load_trace, read_json, read_stream


def recount(trace, digest):
    # This path deliberately uses neither the replay function nor its scoring helper.
    successes = {state: {key for key, bit in row.items() if bit == 1}
                 for state, row in trace["scores"].items()}
    path = [trace["baseline"]]
    visits = Counter(path)
    results = []
    for proposal in trace["rounds"]:
        old, new = path[-1], proposal["candidate"]
        panel = set(proposal["panel"])
        left, right = successes[old] & panel, successes[new] & panel
        win = len(right - left) > len(left - right)
        results.append({"current": old, "candidate": new,
                        "current_hits": len(left), "candidate_hits": len(right),
                        "accepted": win, "returned": win and visits[new] > 0})
        if win:
            path.append(new)
            visits[new] += 1

    holdout = set(trace["holdout"])
    first, last = successes[path[0]] & holdout, successes[path[-1]] & holdout
    return {"schema": 1, "input_sha256": digest, "steps": results,
            "endpoint": path[-1], "accepted": len(path) - 1,
            "returns": len(path) - len(set(path)),
            "holdout": {"tasks": len(holdout), "baseline_hits": len(first),
                        "final_hits": len(last), "gain": len(last - first) - len(first - last)}}


def canonical(value):
    # Compare JSON types strictly. Python equality alone treats True as 1.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def check(trace, digest, supplied):
    expected = recount(trace, digest)
    if not isinstance(supplied, dict):
        return ["report"]
    return sorted(key for key in expected.keys() | supplied.keys()
                  if key not in supplied or key not in expected
                  or canonical(supplied[key]) != canonical(expected[key]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace")
    parser.add_argument("report", help="report path, or - for standard input")
    args = parser.parse_args()
    try:
        trace, digest = load_trace(args.trace)
        supplied, _ = (read_stream(sys.stdin.buffer) if args.report == "-"
                       else read_json(args.report))
        differences = check(trace, digest, supplied)
    except (OSError, ValueError, RecursionError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    if differences:
        print("Mismatch in " + ", ".join(ascii(key) for key in differences), file=sys.stderr)
        return 1
    print("MATCH | input digest, decisions, returns and holdout counts agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
