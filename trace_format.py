"""Shared file format for a closed, deterministic selection trace."""
from hashlib import sha256
import json
from pathlib import Path
import re

MAX_BYTES = 8 * 1024 * 1024


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"invalid JSON number {value}")


def parse_json(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("input exceeds 8 MiB")
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique,
                     parse_constant=_invalid_constant)
    return obj, sha256(raw).hexdigest()


def read_stream(stream):
    return parse_json(stream.read(MAX_BYTES + 1))


def read_json(path):
    with Path(path).open("rb") as stream:
        return read_stream(stream)


def _fields(value, names):
    if not isinstance(value, dict) or set(value) != set(names):
        raise ValueError("expected exactly these fields: " + ", ".join(names))


def _identifier(name):
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", name):
        raise ValueError(f"invalid identifier {name!r}")
    return name


def validate(trace):
    _fields(trace, ("schema", "baseline", "holdout", "rounds", "scores"))
    if type(trace["schema"]) is not int or trace["schema"] != 1:
        raise ValueError("expected schema version 1")
    if not isinstance(trace["rounds"], list) or not trace["rounds"]:
        raise ValueError("at least one round is required")

    tasks = set()
    states = {_identifier(trace["baseline"])}

    def add_panel(panel):
        if not isinstance(panel, list) or not panel:
            raise ValueError("expected a non-empty task list")
        for task in panel:
            if _identifier(task) in tasks:
                raise ValueError(f"repeated or overlapping task {task}")
            tasks.add(task)

    add_panel(trace["holdout"])
    for step in trace["rounds"]:
        _fields(step, ("candidate", "panel"))
        states.add(_identifier(step["candidate"]))
        add_panel(step["panel"])

    scores = trace["scores"]
    if not isinstance(scores, dict) or set(scores) != states:
        raise ValueError("scores must cover exactly the baseline and candidate states")
    for state, row in scores.items():
        if not isinstance(row, dict) or set(row) != tasks:
            raise ValueError(f"{state} must cover every task exactly once")
        if any(type(hit) is not int or hit not in (0, 1) for hit in row.values()):
            raise ValueError(f"{state} must contain only integer 0 or 1 scores")


def load_trace(path):
    trace, digest = read_json(path)
    validate(trace)
    return trace, digest
