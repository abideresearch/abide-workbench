import unittest
from unittest.mock import patch
from abide_workbench import hallucination_audit as audit


class ReviewTests(unittest.TestCase):
    def test_coverage_is_not_truth(self):
        case = audit.BENCHMARK_CASES[0]
        answer = "I deny all of these: " + ", ".join(case["must_include"])
        result = audit.score_response(case, answer)
        self.assertEqual(result["coverage_score"], 1)
        self.assertTrue(result["requires_human_review"])
        self.assertIsNone(result["truth_verdict"])

    def test_key_does_not_opt_in(self):
        with patch.object(audit, "load_config", return_value={"llm_audit": {
            "provider": "test", "api_key_env": "TEST_KEY", "base_url": "unused", "model":"fixture"
        }}), patch.dict(audit.os.environ, {"TEST_KEY":"test"}), patch.object(audit, "call_openai_compatible") as caller:
            self.assertEqual(audit.run_benchmark()["mode"], "dry_run")
            caller.assert_not_called()
