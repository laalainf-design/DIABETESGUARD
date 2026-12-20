"""Knowledge base of the symptom quiz: questions, IF-THEN rules and guidance.
The quiz raises awareness of warning signs. It is not a diagnostic test."""
from rules import R, ISPAD

RED_FLAGS = {
    "drowsy": "Is your child unusually drowsy, confused or hard to wake?",
    "fast_breathing": "Is your child breathing fast, deeply or with difficulty?",
    "vomiting": "Is your child vomiting?",
    "stomach_pain": "Does your child have stomach pain?",
    "fruity_breath": "Does your child's breath smell fruity or like nail polish remover?",
}
QUESTIONS = {
    "thirst": "Has your child been much more thirsty than usual?",
    "urination": "Is your child urinating much more often, or newly wetting the bed?",
    "hunger": "Has your child been much more hungry than usual?",
    "weight_loss": "Has your child lost weight without a clear reason?",
    "fatigue": "Has your child been unusually tired or weak?",
    "blurred_vision": "Has your child complained of blurred vision?",
}

QUIZ_RULES = [
    R("S1", ["drowsy"], "emergency", "∀x (Drowsy(x) → Emergency(x))", "Unusual drowsiness or confusion can signal a serious illness", ISPAD),
    R("S2", ["fast_breathing"], "emergency", "∀x (FastBreathing(x) → Emergency(x))", "Fast, deep or difficult breathing needs emergency assessment", ISPAD),
    R("S3", ["thirst", "urination"], "classic_pattern", "∀x (Thirst(x) ∧ Urination(x) → ClassicPattern(x))", "Excessive thirst together with frequent urination is a classic warning pattern", ISPAD),
    R("S4", ["hunger", "weight_loss"], "classic_pattern", "∀x (Hunger(x) ∧ WeightLoss(x) → ClassicPattern(x))", "Increased hunger together with weight loss is a classic warning pattern", ISPAD),
    R("S5", ["classic_pattern"], "see_doctor_today", "∀x (ClassicPattern(x) → SeeDoctorToday(x))", "Type 1 diabetes in children can worsen within a short time", ISPAD),
    R("S6", ["weight_loss"], "see_doctor_today", "∀x (WeightLoss(x) → SeeDoctorToday(x))", "Unexplained weight loss in a child should be checked without delay", ISPAD),
    R("S7", ["thirst"], "see_doctor_today", "∀x (Thirst(x) → SeeDoctorToday(x))", "Marked thirst is a warning sign that justifies a same-day glucose test", ISPAD),
    R("S8", ["urination"], "see_doctor_today", "∀x (Urination(x) → SeeDoctorToday(x))", "Frequent urination or new bedwetting justifies a same-day glucose test", ISPAD),
    R("S9", ["vomiting", "classic_pattern"], "emergency", "∀x (Vomiting(x) ∧ ClassicPattern(x) → Emergency(x))", "Vomiting with classic signs can indicate DKA", ISPAD),
    R("S10", ["stomach_pain", "classic_pattern"], "emergency", "∀x (StomachPain(x) ∧ ClassicPattern(x) → Emergency(x))", "Stomach pain with classic signs can indicate DKA", ISPAD),
    R("S11", ["fruity_breath"], "emergency", "∀x (FruityBreath(x) → Emergency(x))", "Fruity-smelling breath can be a sign of ketones and DKA", ISPAD),
    R("S12", ["vomiting"], "see_doctor_today", "∀x (Vomiting(x) → SeeDoctorToday(x))", "Vomiting should be discussed with a doctor", ISPAD),
    R("S13", ["stomach_pain"], "see_doctor_today", "∀x (StomachPain(x) → SeeDoctorToday(x))", "Stomach pain should be discussed with a doctor", ISPAD),
    R("S14", ["fatigue"], "book_checkup", "∀x (Fatigue(x) → BookCheckup(x))", "Tiredness has many causes and is worth discussing with a doctor", ISPAD),
    R("S15", ["blurred_vision"], "book_checkup", "∀x (BlurredVision(x) → BookCheckup(x))", "Blurred vision should be examined by a doctor", ISPAD),
    R("S16", ["hunger"], "book_checkup", "∀x (Hunger(x) → BookCheckup(x))", "A lasting change in appetite is worth discussing with a doctor", ISPAD),
    R("SD1", ["quiz_done"], "no_pattern", "QuizDone(x) ∧ no warning conclusion → NoPattern(x)", "No rule for a warning sign fired", ISPAD,
      unless=["emergency", "see_doctor_today", "book_checkup", "has_unknown"]),
    R("SD2", ["has_unknown"], "incomplete", "Unknown(x) ∧ not Emergency(x) → Incomplete(x)", "Some answers were Not sure, and unknown is not the same as no", ISPAD,
      unless=["emergency"]),
]

QUIZ_ADVICE = {
    "emergency": (100, "Seek emergency care now", "Call 1122 or go to the nearest emergency department. Do not wait to finish reading this report."),
    "see_doctor_today": (80, "See a doctor today", "Some answers match warning signs. Ask a doctor for an examination and a blood glucose test today."),
    "book_checkup": (50, "Arrange a check-up", "Some answers are worth discussing with your child's doctor. They have many possible causes."),
    "incomplete": (30, "Some answers are unknown", "Observe your child and speak to a doctor if you are unsure or worried."),
    "no_pattern": (10, "No listed warning pattern found", "This does not rule out diabetes or any other illness. If your child seems unwell, see a doctor."),
}
