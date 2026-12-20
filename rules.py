"""
Production rules of DiabetesGuard.
How:  when all facts in "if_" hold, "then" is derived (Modus Ponens).
      A default rule is blocked if any fact in "unless" holds (non-monotonic reasoning).
Why priority: when several conclusions hold, the most serious is shown first (conflict resolution).
"""

def R(id, if_, then, logic, why, source, unless=()):
    return dict(id=id, if_=set(if_), then=then, logic=logic, why=why,
                source=source, unless=set(unless))

ADA, ISPAD = "ADA Standards of Care", "ISPAD Clinical Practice Guidelines"

RULES = [
    R("R1", ["glucose_low"], "hypoglycemia",
      "∀x (GlucoseBelow70(x) → Hypoglycemia(x))", "Glucose is below 70 mg/dL", ADA),
    R("R2", ["glucose_below_54"], "severe_hypoglycemia",
      "∀x (GlucoseBelow54(x) → SevereHypo(x))", "Glucose is below 54 mg/dL", ADA),
    R("R3", ["unconscious"], "emergency",
      "∀x (Unconscious(x) → Emergency(x))", "Loss of consciousness is life-threatening", ISPAD),
    R("R4", ["seizure"], "emergency",
      "∀x (Seizure(x) → Emergency(x))", "A seizure is life-threatening", ISPAD),
    R("R5", ["severe_hypoglycemia"], "urgent_care",
      "∀x (SevereHypo(x) → UrgentCare(x))", "Severe low glucose needs immediate action", ADA),
    R("R6", ["glucose_high"], "hyperglycemia",
      "∀x (GlucoseAbove250(x) → Hyperglycemia(x))", "Glucose is above 250 mg/dL", ISPAD),
    R("R7", ["ketones_high"], "dka_risk",
      "∀x (Ketones≥1.5(x) → DKARisk(x))", "Ketones are 1.5 mmol/L or more", ISPAD),
    R("R8", ["hyperglycemia", "vomiting"], "dka_risk",
      "∀x (Hyperglycemia(x) ∧ Vomiting(x) → DKARisk(x))", "High glucose with vomiting is a warning sign of DKA", ISPAD),
    R("R9", ["dka_risk", "fast_breathing"], "emergency",
      "∀x (DKARisk(x) ∧ FastBreathing(x) → Emergency(x))", "DKA risk combined with fast breathing", ISPAD),
    R("R10", ["ketones_emergency"], "emergency",
      "∀x (Ketones≥3(x) → Emergency(x))", "Ketones are 3.0 mmol/L or more", ISPAD),
    R("R11", ["dka_risk"], "urgent_care",
      "∀x (DKARisk(x) → UrgentCare(x))", "DKA can worsen quickly", ISPAD),
    R("R12", ["ketones_raised"], "call_doctor",
      "∀x (Ketones≥0.6(x) → CallDoctor(x))", "Ketones are above normal", ISPAD),
    R("R13", ["vomiting"], "call_doctor",
      "∀x (Vomiting(x) → CallDoctor(x))", "Vomiting in a child with diabetes needs medical advice", ISPAD),
    # Rules on the child's own target range (proposal, section 5B)
    R("T1", ["below_target"], "low_alert",
      "∀x (Glucose(x) < TargetLow(x) → LowAlert(x))", "Glucose is below the child's target range", ISPAD),
    R("T2", ["above_target"], "high_alert",
      "∀x (Glucose(x) > TargetHigh(x) → HighAlert(x))", "Glucose is above the child's target range", ISPAD),
    R("T3", ["within_target"], "normal_range",
      "∀x (TargetLow(x) ≤ Glucose(x) ≤ TargetHigh(x) → NormalRange(x))", "Glucose is within the child's target range", ISPAD),
    # Rules using meal and activity records
    R("C1", ["below_target", "recent_activity"], "activity_note",
      "∀x (BelowTarget(x) ∧ RecentActivity(x) → ActivityNote(x))", "Low reading after recent physical activity", ISPAD),
    R("C2", ["above_target", "recent_meal"], "meal_note",
      "∀x (AboveTarget(x) ∧ RecentMeal(x) → MealNote(x))", "High reading after a recent meal", ISPAD),
    # Default rules: hold only until an exception appears
    R("D1", ["hyperglycemia"], "monitor_and_check_ketones",
      "Hyperglycemia(x) ∧ not UrgentCare(x) ∧ not Emergency(x) → Monitor(x)",
      "Glucose is high but no urgent sign has been found", ISPAD,
      unless=["urgent_care", "emergency"]),
    R("D2", ["within_target", "glucose_not_alarming"], "routine_care",
      "WithinTarget(x) ∧ not Abnormal(x) → Routine(x)",
      "Glucose is within target and no warning sign has been found", ADA,
      unless=["urgent_care", "emergency", "call_doctor", "vomiting", "fast_breathing",
              "shaking", "sweating"]),
]

# conclusion: (priority, message). Higher number = more serious.
ADVICE = {
    "emergency": (100, "EMERGENCY: Call 1122 or go to the nearest emergency department now. Give nothing by mouth to a child who is unconscious or having a seizure."),
    "urgent_care": (80, "URGENT: Contact the child's doctor or hospital now and follow their emergency plan."),
    "hypoglycemia": (70, "LOW SUGAR: Only if the child is awake and can swallow, give fast-acting sugar as per the doctor's plan and recheck in 15 minutes."),
    "call_doctor": (60, "CALL DOCTOR: There is a finding (raised ketones or vomiting) that a doctor should know about."),
    "monitor_and_check_ketones": (40, "Glucose is high: check ketones and monitor as per the doctor's plan."),
    "low_alert": (65, "LOW ALERT: Blood sugar is below this child's target range."),
    "high_alert": (45, "HIGH ALERT: Blood sugar is above this child's target range."),
    "activity_note": (30, "Physical activity can lower blood sugar. Mention this episode to the doctor."),
    "meal_note": (30, "Blood sugar can rise after a meal. Recheck as per the doctor's plan."),
    "normal_range": (15, "NORMAL: Blood sugar is within this child's target range."),
    "routine_care": (10, "No warning rule fired. Continue regular care. If the child seems unwell, speak to the doctor."),
}
