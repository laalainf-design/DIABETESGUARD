"""
Pattern-based language understanding.
It only extracts facts from text. It makes no medical decision; that is the rule engine's job.
"""
import re

PATTERNS = {
    "shaking": r"shak(ing|y)|trembl\w*",
    "sweating": r"sweat\w*",
    "vomiting": r"vomit\w*|throwing up|threw up",
    "fast_breathing": r"breathing (very )?(fast|quickly|rapidly)|(fast|rapid) breathing",
    "unconscious": r"unconscious|unresponsive|passed out|fainted|not responding|won'?t wake( up)?",
    "seizure": r"seizures?|convuls\w*|fits",
}
NEGATION = r"\b(no|not|never|without|isn'?t|doesn'?t|don'?t|hasn'?t)\b[\w\s]{0,15}$"
NUM = r"(\d+(?:\.\d+)?)"


def parse(text):
    t = text.lower().replace("\u2019", "'")
    out = {"glucose": None, "ketones": None, "symptoms": {}}
    k = re.search(r"ketones?[^\d,.;]{0,25}" + NUM, t)
    if k:
        out["ketones"] = float(k.group(1))
    g = re.search(r"(?:sugar|glucose|bsl?)\b[^\d,.;]{0,25}" + NUM, t)
    if g:
        out["glucose"] = float(g.group(1))
    for name, pat in PATTERNS.items():
        for clause in re.split(r"[,.;]|\bbut\b|\band\b", t):
            m = re.search(pat, clause)
            if m:
                out["symptoms"][name] = not re.search(NEGATION, clause[:m.start()])
    return out
