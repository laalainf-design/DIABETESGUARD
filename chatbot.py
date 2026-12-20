"""
Dialogue manager.
Keeps what is known about the current case, runs the reasoner after every message,
and asks for the most important missing fact.
"""
import re
from knowledge_base import build_facts, DEFAULT_TARGET
from inference import forward_chain, prioritized_advice
from nlu import parse


def new_state(target=DEFAULT_TARGET, context=()):
    return {"glucose": None, "ketones": None, "symptoms": {}, "asked": None,
            "target": target, "context": set(context)}


def next_question(state, facts):
    """Return (key, question) for the most important unknown fact, or None."""
    s = state["symptoms"]
    if "emergency" in facts:
        return None
    if state["glucose"] is None:
        return "glucose", "What is the child's blood sugar in mg/dL?"
    if "glucose_low" in facts and "unconscious" not in s:
        return "unconscious", "Is the child unconscious or unresponsive? (yes / no)"
    if "glucose_high" in facts and state["ketones"] is None:
        return "ketones", "Have you checked blood ketones? Send the value in mmol/L."
    if "glucose_high" in facts and "vomiting" not in s:
        return "vomiting", "Is the child vomiting? (yes / no)"
    if facts & {"glucose_high", "ketones_high"} and "fast_breathing" not in s:
        return "fast_breathing", "Is the child breathing faster than usual? (yes / no)"
    return None


def respond(state, text):
    found = parse(text)
    asked = state["asked"]
    bare = text.strip().lower().rstrip(".!")
    if asked in ("glucose", "ketones") and re.fullmatch(r"\d+(\.\d+)?", bare):
        found[asked] = float(bare)
    elif asked and asked not in ("glucose", "ketones") and asked not in found["symptoms"]:
        if re.match(r"(yes|yeah|yep|he is|she is)\b", bare) and "not" not in bare:
            found["symptoms"][asked] = True
        elif re.match(r"(no|nope)\b", bare):
            found["symptoms"][asked] = False

    note = ""
    g, k = found["glucose"], found["ketones"]
    if g is not None:
        if 10 <= g <= 700:
            state["glucose"] = g
            state["new_reading"] = g
        else:
            note = (f"I read the blood sugar as {g:g}, which does not look like a mg/dL value. "
                    "Please recheck the number and unit (mmol/L x 18 = mg/dL). "
                    "If the child seems very unwell, do not wait for this app: call 1122.\n\n")
    if k is not None:
        if 0 <= k <= 15:
            state["ketones"] = k
        else:
            note += f"A ketone value of {k:g} mmol/L looks wrong. Please recheck it.\n\n"
    state["symptoms"].update(found["symptoms"])

    symptoms = [x for x, v in state["symptoms"].items() if v]
    facts, trace, _ = forward_chain(build_facts(state["glucose"], state["ketones"], symptoms,
                                                 state["target"], state["context"]))
    advice = prioritized_advice(facts)
    parts = [f"**{a}**" if i == 0 else a for i, a in enumerate(advice)]
    if trace:
        parts.append("*Why:* " + "; ".join(f"{r['id']} ({r['why']})" for r in trace))
    q = next_question(state, facts)
    state["asked"] = q[0] if q else None
    if q:
        parts.append(q[1])
    elif not advice:
        parts.append("I cannot reach a conclusion from this. That does not mean the child is safe. "
                     "If the child seems unwell, contact a doctor.")
    return note + "\n\n".join(parts)
