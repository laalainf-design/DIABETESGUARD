"""
Inference engine of DiabetesGuard.
forward_chain:  facts -> conclusions (data-driven). Used when the parent gives data and needs a result.
backward_chain: goal -> proof (goal-driven).        Used to verify a specific suspicion.
"""
from rules import RULES, ADVICE


def forward_chain(initial, rules=RULES):
    facts, trace = set(initial), []
    strict = [r for r in rules if not r["unless"]]
    changed = True
    while changed:                      # repeat until no new fact is derived (fixpoint)
        changed = False
        for r in strict:
            if r["if_"] <= facts and r["then"] not in facts:
                facts.add(r["then"])    # Modus Ponens
                trace.append(r)
                changed = True
    blocked = []
    for r in [r for r in rules if r["unless"]]:   # defaults run last, after all exceptions are known
        if r["if_"] <= facts:
            hits = r["unless"] & facts
            if hits:
                blocked.append((r, hits))
            else:
                facts.add(r["then"])
                trace.append(r)
    return facts, trace, blocked


def prioritized_advice(facts):
    """Conflict resolution: highest priority first. Oral-sugar advice is withheld
    if the child is unconscious or having a seizure."""
    hide = {"hypoglycemia"} if facts & {"unconscious", "seizure"} else set()
    found = [ADVICE[f] for f in facts if f in ADVICE and f not in hide]
    return [msg for _, msg in sorted(found, reverse=True)]


def backward_chain(goal, facts, depth=0, seen=frozenset()):
    """Return (proved?, proof lines). Works backwards from the goal using strict rules."""
    pad = "    " * depth
    if goal in facts:
        return True, [f"{pad}[YES] {goal}  (given fact)"]
    rules = [r for r in RULES if r["then"] == goal and not r["unless"]]
    if not rules or goal in seen:
        return False, [f"{pad}[NO]  {goal}  (not in facts)"]
    lines = [f"{pad}[?]   {goal}"]
    for r in rules:
        lines.append(f"{pad}  try {r['id']}: needs {' AND '.join(sorted(r['if_']))}")
        ok_all = True
        for cond in sorted(r["if_"]):
            ok, sub = backward_chain(cond, facts, depth + 1, seen | {goal})
            lines += sub
            ok_all = ok_all and ok
        if ok_all:
            lines.append(f"{pad}[YES] {goal}  (proved by {r['id']})")
            return True, lines
    lines.append(f"{pad}[NO]  {goal}  (no rule could prove it)")
    return False, lines
