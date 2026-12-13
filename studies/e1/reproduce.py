"""Rebuild both E1 traces from frozen programs, including rejected proposals."""
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from batory_replay import replay
from trace_format import load_trace, read_json
from verify import canonical, check

RAW_F2 = "def!&|fc&a!f&||!&"
PROGRAM_DIGEST = "406411af179f2af44f5d295767d5de0042548e688ba2940484c57610ff037695"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(value.encode("ascii")).hexdigest()


def target(bits):
    a, b, c, d, e, f = map(int, bits)
    return int(((a != c) and (b or e)) or (d and not f))


def predict(code, bits):
    require(1 <= len(code) <= 17, "invalid length")
    stack = []
    for pos, op in enumerate(code, 1):
        if op in "abcdef":
            stack.append(int(bits["abcdef".index(op)]))
        elif op == "!":
            require(stack, f"underflow at {pos}")
            stack[-1] ^= 1
        else:
            require(op in "&|^", "invalid operator")
            require(len(stack) >= 2, f"underflow at {pos}")
            b = stack.pop()
            a = stack.pop()
            stack.append({"&": a & b, "|": a | b, "^": a ^ b}[op])
    require(len(stack) == 1, "invalid stack depth")
    return stack[0]


def run_arm(arm, codes, domain):
    require(len(codes) == 6, "expected start and five proposals")
    ids = ["p" + digest(p)[:16] for p in codes]
    panels = [domain[i:i+6] for i in range(12, 42, 6)]
    holdout = domain[42:]
    scores = {key: {x: int(predict(code, x) == target(x)) for x in domain}
              for key, code in zip(ids, codes)}
    rebuilt = dict(schema=1, baseline=ids[0], holdout=holdout,
                   rounds=[dict(candidate=k, panel=p) for k, p in zip(ids[1:], panels)],
                   scores={k: {x: row[x] for x in domain[12:]} for k, row in scores.items()})
    trace, sha = load_trace(HERE / f"{arm}-trace.json")
    require(canonical(trace) == canonical(rebuilt), f"{arm} trace mismatch")
    saved, _ = read_json(HERE / f"{arm}-report.json")
    report = replay(trace, sha)
    require(canonical(saved) == canonical(report), f"{arm} report mismatch")
    require(not check(trace, sha, saved), f"{arm} verifier disagreement")
    held = {key: sum(row[x] for x in holdout) for key, row in scores.items()}
    regressions = sum(step["accepted"] and held[step["candidate"]] < held[step["current"]]
                      for step in report["steps"])
    return dict(selected=report["holdout"]["final_hits"], gain=report["holdout"]["gain"],
                candidates=[held[key] for key in ids], last_full=sum(scores[ids[-1]].values()),
                regressions=regressions, returns=report["returns"],
                accepted=[i for i, step in enumerate(report["steps"], 1) if step["accepted"]],
                local=[(s["current_hits"], s["candidate_hits"]) for s in report["steps"]])


def reproduce():
    codes, sha = read_json(HERE / "programs.json")
    require(sha == PROGRAM_DIGEST, "program snapshot changed")
    require(codes["C"][0] == codes["F"][0], "baseline mismatch")
    require(codes["F"][2] == RAW_F2[:-1], "unexpected correction")
    try:
        predict(RAW_F2, "000000")
    except ValueError as exc:
        require(str(exc) == "underflow at 17", "unexpected error")
    else:
        raise ValueError("the original F2 must fail")
    domain = sorted((format(i, "06b") for i in range(64)), key=lambda x: digest("E1:314159:" + x))
    return {arm: run_arm(arm, codes[arm], domain) for arm in ("F", "C")}


if __name__ == "__main__":
    results = reproduce()
    print("Strict run incomplete | corrected exploratory replay")
    for arm, row in results.items():
        print(f"{arm} | local {row['local']} | holdout by proposal {row['candidates']}")
        print(f"{arm} | accepted {row['accepted']} | final {row['selected']}/22 "
              f"| gain {row['gain']:+d} | last proposal {row['last_full']}/64 "
              f"| returns {row['returns']} | regressions {row['regressions']}")
    print("Feedback criterion met:", results["F"]["gain"] > max(0, results["C"]["gain"]))
