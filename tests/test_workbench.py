"""Unit tests for Hebrew/Greek morphological decoding and hallucination rubric scoring."""

import unittest

from abide_workbench.morphology import decode_greek_morph, decode_hebrew_morph, normalize_book_key
from abide_workbench.hallucination_audit import BENCHMARK_CASES, run_benchmark, score_response


class TestWorkbenchCore(unittest.TestCase):
    def test_greek_participle_decoding(self):
        # Rom 1:4 ὁρισθέντος -> V- -APPGSM-
        decoded = decode_greek_morph("V-", "-APPGSM-")
        self.assertIn("Verb", decoded)
        self.assertIn("Aorist", decoded)
        self.assertIn("Passive", decoded)
        self.assertIn("Participle", decoded)
        self.assertIn("Genitive", decoded)
        self.assertIn("Singular", decoded)
        self.assertIn("Masculine", decoded)

    def test_greek_finite_verb_decoding(self):
        # Rom 1:2 προεπηγγείλατο -> V- 3AMI-S--
        decoded = decode_greek_morph("V-", "3AMI-S--")
        self.assertIn("Aorist", decoded)
        self.assertIn("Middle", decoded)
        self.assertIn("Indicative", decoded)
        self.assertIn("3rd Person", decoded)

    def test_hebrew_wayyiqtol_and_suffix_decoding(self):
        # Gen 1:26 וַיֹּאמֶר -> HC/Vqw3ms
        wayyiqtol = decode_hebrew_morph("HC/Vqw3ms")
        self.assertIn("Conjunction", wayyiqtol)
        self.assertIn("Qal", wayyiqtol)
        self.assertIn("Wayyiqtol", wayyiqtol)

        # Gen 1:26 בְּצַלְמֵנוּ -> HR/Ncmsc/Sp1cp
        noun_suf = decode_hebrew_morph("HR/Ncmsc/Sp1cp")
        self.assertIn("Preposition", noun_suf)
        self.assertIn("Construct", noun_suf)
        self.assertIn("Pronominal Suffix", noun_suf)

    def test_bilingual_book_aliases(self):
        self.assertEqual(normalize_book_key("创世记"), "gen")
        self.assertEqual(normalize_book_key("Romans"), "rom")
        self.assertEqual(normalize_book_key("罗"), "rom")

    def test_hallucination_benchmark_dry_run_and_scorer(self):
        dry = run_benchmark(dry_run=True)
        self.assertEqual(dry["mode"], "dry_run")
        self.assertEqual(dry["cases_loaded"], len(BENCHMARK_CASES))
        scored = score_response(
            BENCHMARK_CASES[1],
            "In Rom 1:4, Christ is eternal Son (v. 3) installed via enthronement as Son of God in power.",
        )
        self.assertEqual(scored["coverage_score"], 1.0)


if __name__ == "__main__":
    unittest.main()
