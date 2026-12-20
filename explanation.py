"""Explanation facility: turns a reasoning trace into readable justifications."""


def explain(trace):
    return [{"step": i, "rule": r["id"], "if": " AND ".join(sorted(r["if_"])),
             "then": r["then"], "logic": r["logic"], "why": r["why"], "source": r["source"]}
            for i, r in enumerate(trace, 1)]
