"""Reconstruct E2, E3 and E2.1 from anonymized proposal streams. Offline only."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from batory_replay import replay
from trace_format import validate, read_json
from verify import check

METHODS = ("strict", "tie", "adaptive", "multi", "sign")
SEEDS = (211, 307, 419)


def digest(s):
    return sha256(s.encode("ascii")).hexdigest()


def pairs(names):
    return ["".join(pair) for pair in combinations(names, 2)]


def bits(n):
    return [format(i, f"0{n}b") for i in range(2 ** n)]


def boolean(code, x):
    if len(code) == 3:
        a, b = [int(x[ord(k) - 97]) for k in code[:2]]
        return {"x": a ^ b, "a": a & b, "o": a | b}[code[2]]
    a, b, c, d = [int(x[ord(k) - 97]) for k in code]
    return a ^ b ^ (c & d)


def e2():
    raw, _ = read_json(HERE / "e2/proposals.json")

    def rank(s):
        return digest("E23:142:" + s)

    targets = []
    for op in "xao":
        order = sorted(pairs("abcdef"), key=lambda p: rank(op + p))
        targets.extend(p + op for p in order[:10])
    inputs = sorted(bits(6), key=rank)
    for j, t in enumerate(sorted(targets, key=lambda k: rank("order" + k))):
        for arm in "FC":
            codes = [row.split()[j] for row in [raw["base"], *raw[arm]]]
            yield arm, 142, t, codes, inputs[10:30], inputs[30:50], inputs[50:]


def e21():
    raw, _ = read_json(HERE / "e21/choices.json")
    bank = [p + q for p in pairs("abcdefgh") for q in pairs("abcdefgh")
            if set(p).isdisjoint(q)]

    def rank(s):
        return digest("E21/" + s)

    targets = sorted(bank, key=lambda k: rank("target/" + k))[:30]
    grid = bits(8)
    table = {p: {x: boolean(p, x) for x in grid} for p in bank}
    for batch, seed in enumerate(SEEDS):
        inputs = sorted(grid, key=lambda x: rank(f"{seed}/input/{x}"))
        order = sorted(targets, key=lambda k: rank(f"{seed}/order/{k}"))
        for j, t in enumerate(order):
            pool = bank
            options = []
            for r in range(6):
                seen = inputs[:4 + 2 * r]
                pool = [p for p in pool if all(table[p][x] == table[t][x] for x in seen)]
                options.append(sorted(pool, key=lambda p: rank(f"{seed}/{j}/{r}/{p}"))[:4])
            for arm in "FC":
                codes = [options[0][0]]
                for r, line in enumerate(raw[arm], 1):
                    index = int("".join(line.split())[batch * 30 + j])
                    codes.append(options[r][index])
                yield arm, seed, t, codes, inputs[30:60], inputs[60:90], inputs[90:218]


def decide(method, left, right, extra_left, extra_right):
    """Sets contain task IDs solved by the incumbent or challenger."""
    delta = len(right) - len(left)
    extra = method in ("multi", "sign") or (method == "adaptive" and delta == 0)
    if extra:
        left, right = left | extra_left, right | extra_right
    if method == "sign":
        n = len(left ^ right)
        wins = len(right - left)
        return 10 * sum(comb(n, k) for k in range(wins, n + 1)) <= 2 ** n, extra
    return (len(right) >= len(left) if method == "tie" else len(right) > len(left)), extra


def verify_strict(codes, panels, held, successes, path):
    trace = dict(schema=1, baseline=codes[0], holdout=held,
                 rounds=[dict(panel=p, candidate=c) for p, c in zip(panels, codes[1:])],
                 scores={c: {x: int(x in solved) for x in sum(panels, []) + held}
                         for c, solved in successes.items()})
    validate(trace)
    key = digest(json.dumps(trace, sort_keys=True))
    report = replay(trace, key)
    if check(trace, key, report) or report["holdout"]["final_hits"] != path[-1]:
        raise ValueError("Strict replay mismatch")
    current = codes[0]
    for i, step in enumerate(report["steps"], 1):
        if step["accepted"]:
            current = step["candidate"]
        if len(successes[current].intersection(held)) != path[i]:
            raise ValueError("Round mismatch")


def evaluate(arm, seed, target, codes, primary, reserve, held):
    width = len(primary) // 5
    panels = [primary[i:i+width] for i in range(0, len(primary), width)]
    solved = {c: {x for x in primary + reserve + held if boolean(c, x) == boolean(target, x)}
              for c in set(codes)}
    hits = {c: len(row.intersection(held)) for c, row in solved.items()}
    for method in METHODS:
        p = codes[0]
        visited = {p}
        path = [hits[p]]
        stats = Counter()
        for i, q in enumerate(codes[1:]):
            a = set(panels[i])
            b = set(reserve[i*width:(i+1)*width])
            left, right = solved[p] & a, solved[q] & a
            win, extra = decide(method, left, right, solved[p] & b, solved[q] & b)
            tied = p != q and len(left) == len(right)
            changed = win and p != q
            stats.update(dict(cost=width * (1 + int(extra)), distinct=int(p != q),
                              ties=int(tied), changes=int(changed),
                              cycles=int(changed and q in visited),
                              missed=int(not win and hits[q] > hits[p]),
                              missed_ties=int(not win and tied and hits[q] > hits[p]),
                              regressions=int(win and hits[q] < hits[p])))
            if win:
                p = q
                visited.add(p)
            path.append(hits[p])
        if method == "strict":
            verify_strict(codes, panels, held, solved, path)
        yield dict(arm=arm, seed=seed, task=target, method=method, path=path,
                   size=len(held), **stats)


def aggregate(rows):
    return {method: summarize([r for r in rows if r["method"] == method]) for method in METHODS}


def summarize(rows):
    totals = {k: sum(row[k] for row in rows) for k in
              ("cost", "distinct", "ties", "changes", "cycles", "missed", "missed_ties",
               "regressions", "size")}
    totals["path"] = list(map(sum, zip(*(r["path"] for r in rows))))
    return totals


def analyze(stream):
    rows = [row for args in stream for row in evaluate(*args)]
    groups = {}
    seeds = sorted({row["seed"] for row in rows})
    for arm in ("all", "F", "C"):
        for seed in ["all", *seeds]:
            subset = [r for r in rows if arm in ("all", r["arm"]) and seed in ("all", r["seed"])]
            groups[f"{arm}-{seed}"] = aggregate(subset)
    events = {}
    for arm in "FC":
        counts = Counter(r["task"] for r in rows if r["arm"] == arm and
                         r["method"] == "strict" and r["missed_ties"])
        events[arm] = dict(any=len(counts), repeated=sum(n >= 2 for n in counts.values()))
    tasks = sorted({r["task"] for r in rows})
    delta = []
    for t in tasks:
        subset = [r for r in rows if r["task"] == t]
        difference = sum((1 if r["method"] == "tie" else -1) * r["path"][-1]
                         for r in subset if r["method"] in ("tie", "strict"))
        delta.append(100 * difference / (len(seeds) * 2 * subset[0]["size"]))
    rng = random.Random(142 if seeds == [142] else 211307419)
    samples = sorted(sum(rng.choices(delta, k=30))/30 for _ in range(10000))
    return dict(groups=groups, events=events,
                tie_minus_strict_pp=[statistics.mean(delta), samples[249], samples[9749]])


def rebuild():
    return {"E2": analyze(e2()), "E2.1": analyze(e21())}


if __name__ == "__main__":
    results = rebuild()
    expected, _ = read_json(HERE / "results.json")
    if results != expected:
        raise SystemExit("Mismatch against studies/results.json")
    for study, data in results.items():
        print(study, " |  policy     final hits   pairs   missed   regressions")
        for method, row in data["groups"]["all-all"].items():
            print(f"{method:14} {row['path'][-1]:5}/{row['size']:<5}"
                  f" {row['cost']:7} {row['missed']:8} {row['regressions']:8}")
        print("Strict missed-tie tasks", data["events"])
    print("MATCH | 240 strict trajectories and all policy summaries")
