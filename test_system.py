"""Automated test cases. Run: python -m unittest -v"""
import unittest
from knowledge_base import build_facts
from inference import forward_chain, backward_chain, prioritized_advice
from chatbot import new_state, respond
from nlu import parse
from quiz_kb import QUIZ_RULES


def run(g=None, k=None, s=()):
    return forward_chain(build_facts(g, k, s))[0]


class Reasoning(unittest.TestCase):
    def test_routine(self):
        self.assertIn("routine_care", run(120))

    def test_low(self):
        self.assertIn("hypoglycemia", run(58))

    def test_severe_low_chains_to_urgent(self):
        self.assertIn("urgent_care", run(45))

    def test_high_default(self):
        self.assertIn("monitor_and_check_ketones", run(300))

    def test_default_is_defeated(self):
        self.assertNotIn("monitor_and_check_ketones", run(300, 2.0))

    def test_emergency_has_top_priority(self):
        self.assertTrue(prioritized_advice(run(300, 2.0, ["fast_breathing"]))[0].startswith("EMERGENCY"))

    def test_no_oral_sugar_if_unconscious(self):
        advice = prioritized_advice(run(45, None, ["unconscious"]))
        self.assertFalse(any(a.startswith("LOW SUGAR") for a in advice))

    def test_backward(self):
        self.assertTrue(backward_chain("emergency", build_facts(300, 2.0, ["fast_breathing"]))[0])


class Chat(unittest.TestCase):
    def test_extraction(self):
        p = parse("my son's sugar is 300 and he is vomiting")
        self.assertEqual(p["glucose"], 300)
        self.assertTrue(p["symptoms"]["vomiting"])

    def test_negation(self):
        self.assertFalse(parse("he is not vomiting")["symptoms"]["vomiting"])

    def test_follow_up_and_memory(self):
        s = new_state()
        self.assertIn("ketones", respond(s, "sugar is 300"))
        self.assertIn("URGENT", respond(s, "2"))
        self.assertEqual(s["ketones"], 2)

    def test_yes_answer(self):
        s = new_state()
        respond(s, "sugar is 58")
        self.assertIn("EMERGENCY", respond(s, "yes"))

    def test_suspicious_unit(self):
        s = new_state()
        self.assertIn("recheck", respond(s, "sugar is 4"))
        self.assertIsNone(s["glucose"])


class Proposal(unittest.TestCase):
    def test_above_child_target(self):
        self.assertIn("high_alert", run(200))

    def test_target_is_per_child(self):
        f = forward_chain(build_facts(200, None, (), target=(80, 220)))[0]
        self.assertIn("normal_range", f)

    def test_below_child_target(self):
        f = forward_chain(build_facts(75, None, (), target=(80, 180)))[0]
        self.assertIn("low_alert", f)
        self.assertNotIn("routine_care", f)

    def test_activity_rule(self):
        f = forward_chain(build_facts(60, None, (), context={"recent_activity"}))[0]
        self.assertIn("activity_note", f)

    def test_meal_rule(self):
        f = forward_chain(build_facts(220, None, (), context={"recent_meal"}))[0]
        self.assertIn("meal_note", f)

    def test_database(self):
        import os, tempfile, database as db
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.db")
            cid = db.add_child("Ali", 8, 70, 180, path)
            db.add_reading(cid, 140, path)
            db.add_log(cid, "meal", "Rice", path)
            self.assertEqual(db.readings(cid, path)[0]["glucose"], 140)
            self.assertIn("recent_meal", db.recent_context(cid, path))


def quiz(*yes, unknown=False):
    facts = set(yes) | {"quiz_done"} | ({"has_unknown"} if unknown else set())
    return forward_chain(facts, QUIZ_RULES)[0]


class Quiz(unittest.TestCase):
    def test_classic_pattern(self):
        self.assertIn("see_doctor_today", quiz("thirst", "urination"))

    def test_dka_combination(self):
        self.assertIn("emergency", quiz("thirst", "urination", "vomiting"))

    def test_red_flag_alone(self):
        self.assertIn("emergency", quiz("drowsy"))

    def test_fatigue_only(self):
        f = quiz("fatigue")
        self.assertIn("book_checkup", f)
        self.assertNotIn("emergency", f)

    def test_all_no(self):
        self.assertIn("no_pattern", quiz())

    def test_not_sure_is_not_no(self):
        f = quiz(unknown=True)
        self.assertIn("incomplete", f)
        self.assertNotIn("no_pattern", f)

    def test_reminders(self):
        import os, tempfile, database as db
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.db")
            db.add_reminder(1, "As prescribed", "After breakfast", "08:00", p)
            rid = db.reminders(1, p)[0]["id"]
            db.delete_reminder(rid, p)
            self.assertEqual(db.reminders(1, p), [])


if __name__ == "__main__":
    unittest.main()
