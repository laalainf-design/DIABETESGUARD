"""
Knowledge base of DiabetesGuard.
What: domain knowledge (thresholds, ontology) and the mapping from raw input to symbolic facts.
Why:  knowledge is kept separate from reasoning, so a threshold can change without touching the engine.
When: first step after the parent provides any data.
"""

# Glucose in mg/dL, ketones in mmol/L. Verify against current ADA and ISPAD guidelines.
THRESHOLDS = {
    "severe_low": 54,
    "low": 70,
    "high": 250,
    "ketone_raised": 0.6,
    "ketone_high": 1.5,
    "ketone_emergency": 3.0,
}

# ONTOLOGY / SEMANTIC NETWORK: (subject, relation, object)
ONTOLOGY = [
    ("Hypoglycemia", "is_a", "DiabetesComplication"),
    ("SevereHypoglycemia", "is_a", "Hypoglycemia"),
    ("Hyperglycemia", "is_a", "DiabetesComplication"),
    ("DKA", "is_a", "DiabetesComplication"),
    ("Hypoglycemia", "has_symptom", "Shaking"),
    ("Hypoglycemia", "has_symptom", "Sweating"),
    ("DKA", "has_symptom", "Vomiting"),
    ("DKA", "has_symptom", "FastBreathing"),
    ("DKA", "indicated_by", "HighKetones"),
]

SYMPTOMS = {
    "shaking": "Shaking",
    "sweating": "Sweating",
    "vomiting": "Vomiting",
    "fast_breathing": "Fast breathing",
    "unconscious": "Unconscious",
    "seizure": "Seizure",
}


DEFAULT_TARGET = (70, 180)  # editable per child, as set by the child's doctor


def build_facts(glucose, ketones, symptoms, target=DEFAULT_TARGET, context=()):
    """Convert numbers into symbolic facts, e.g. 58 -> glucose_low.
    None means not measured (unknown)."""
    t = THRESHOLDS
    facts = set(symptoms) | set(context)
    if glucose is not None:
        low, high = target
        facts.add("below_target" if glucose < low else
                  "above_target" if glucose > high else "within_target")
    if glucose is not None:
        if glucose < t["severe_low"]:
            facts |= {"glucose_below_54", "glucose_low"}
        elif glucose < t["low"]:
            facts.add("glucose_low")
        elif glucose > t["high"]:
            facts.add("glucose_high")
        else:
            facts.add("glucose_not_alarming")
    if ketones is not None:
        if ketones >= t["ketone_emergency"]:
            facts |= {"ketones_emergency", "ketones_high", "ketones_raised"}
        elif ketones >= t["ketone_high"]:
            facts |= {"ketones_high", "ketones_raised"}
        elif ketones >= t["ketone_raised"]:
            facts.add("ketones_raised")
        else:
            facts.add("ketones_normal")
    return facts
