"""Replay a fixed sequence of improvement proposals from binary task scores."""
import argparse
import json
import sys

from trace_format import load_trace


def replay(trace, digest):
    """Score a validated trace. The holdout is read only after selection."""
    baseline = current = trace["baseline"]
    visited = {baseline}
    steps = []

    def hits(state, tasks):
        return sum(trace["scores"][state][task] for task in tasks)

    for step in trace["rounds"]:
        candidate = step["candidate"]
        before = hits(current, step["panel"])
        after = hits(candidate, step["panel"])
        accepted = after > before
        steps.append(dict(current=current, candidate=candidate,
                          current_hits=before, candidate_hits=after,
                          accepted=accepted, returned=accepted and candidate in visited))
        if accepted:
            current = candidate
            visited.add(current)

    panel = trace["holdout"]
    start, end = hits(baseline, panel), hits(current, panel)
    return dict(schema=1, input_sha256=digest, steps=steps, endpoint=current,
                accepted=sum(step["accepted"] for step in steps),
                returns=sum(step["returned"] for step in steps),
                holdout=dict(tasks=len(panel), baseline_hits=start, final_hits=end,
                             gain=end - start))


def summary(report):
    lines = []
    for i, step in enumerate(report["steps"], start=1):
        decision = "accept" if step["accepted"] else "keep current"
        if step["returned"]:
            decision += " (return)"
        lines.append(f"{i}. {step['current']} {step['current_hits']} vs "
                     f"{step['candidate']} {step['candidate_hits']} | {decision}")
    h = report["holdout"]
    lines.append(f"Endpoint {report['endpoint']} | accepted {report['accepted']} "
                 f"| returns {report['returns']}")
    lines.append(f"Holdout {h['baseline_hits']}/{h['tasks']} -> "
                 f"{h['final_hits']}/{h['tasks']} | gain {h['gain']:+d}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace")
    parser.add_argument("--json", action="store_true", help="print a machine-readable report")
    args = parser.parse_args()
    try:
        report = replay(*load_trace(args.trace))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Invalid trace: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2) if args.json else summary(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
