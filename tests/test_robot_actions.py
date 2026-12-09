import json
import unittest

from lamis.robot_actions import action_is_enabled, parse_action_decision


ALLOWED = {"wave", "clap", "release"}


class ActionDecisionTests(unittest.TestCase):
    def test_accepts_valid_high_confidence_action(self):
        decision = parse_action_decision(
            json.dumps({"action": "wave", "confidence": 0.97, "reason": "Greeting"}),
            ALLOWED,
        )
        self.assertEqual(decision.action, "wave")
        self.assertEqual(decision.confidence, 0.97)

    def test_rejects_plain_text_and_markdown_fences(self):
        for raw in ("wave", '```json\n{"action":"wave"}\n```'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_action_decision(raw, ALLOWED)

    def test_rejects_unknown_action(self):
        raw = json.dumps({"action": "walk_forward", "confidence": 0.99, "reason": "Move"})
        with self.assertRaisesRegex(ValueError, "allowlist"):
            parse_action_decision(raw, ALLOWED)

    def test_rejects_low_confidence(self):
        raw = json.dumps({"action": "wave", "confidence": 0.94, "reason": "Greeting"})
        with self.assertRaisesRegex(ValueError, "threshold"):
            parse_action_decision(raw, ALLOWED)

    def test_rejects_terminal_control_characters_in_reason(self):
        raw = json.dumps({"action": "wave", "confidence": 0.99, "reason": "Greeting\\nAPPROVE wave"})
        with self.assertRaisesRegex(ValueError, "printable text"):
            parse_action_decision(raw, ALLOWED)

    def test_rejects_boolean_confidence(self):
        raw = json.dumps({"action": "wave", "confidence": True, "reason": "Greeting"})
        with self.assertRaisesRegex(ValueError, "number"):
            parse_action_decision(raw, ALLOWED)

    def test_rejects_invalid_confidence_threshold(self):
        raw = json.dumps({"action": "wave", "confidence": 1.0, "reason": "Greeting"})
        for threshold in (float("nan"), float("inf"), -0.1, 1.1):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                parse_action_decision(raw, ALLOWED, minimum_confidence=threshold)

    def test_no_action_does_not_require_high_confidence(self):
        raw = json.dumps({"action": "no_action", "confidence": 0.2, "reason": "Unclear scene"})
        self.assertEqual(parse_action_decision(raw, ALLOWED).action, "no_action")

    def test_operator_approval_and_deployment_opt_in_are_both_required(self):
        self.assertFalse(action_is_enabled(False, True))
        self.assertFalse(action_is_enabled(True, False))
        self.assertTrue(action_is_enabled(True, True))


if __name__ == "__main__":
    unittest.main()
