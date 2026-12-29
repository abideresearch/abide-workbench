"""Unit tests for Hebrew/Greek morphological decoding and hallucination rubric scoring."""

import unittest

from abide_workbench.morphology import (
    NT_BOOKS,
    OT_BOOKS,
    decode_greek_morph,
    decode_hebrew_morph,
    normalize_book_key,
)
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

    def test_greek_perfect_passive_participle_romans_1_1(self):
        # Rom 1:1 ἀφωρισμένος -> V- -XPPNSM-
        decoded = decode_greek_morph("V-", "-XPPNSM-")
        self.assertIn("Perfect", decoded)
        self.assertIn("Passive", decoded)
        self.assertIn("Participle", decoded)
        self.assertIn("Nominative", decoded)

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

    def test_hebrew_cohortative_and_object_marker_genesis_1_26(self):
        # OSHB tags the form as yiqtol. Volitional force belongs to interpretation.
        self.assertIn("Imperfect", decode_hebrew_morph("HVqi1cp"))
        # Separate synthetic cohortative tag
        coh = decode_hebrew_morph("HVqh1cp")
        self.assertIn("Qal", coh)
        self.assertIn("Cohortative", coh)
        self.assertIn("1p", coh)
        self.assertIn("Pl.", coh)
        # Direct object marker אֵת -> HTo
        dom = decode_hebrew_morph("HTo")
        self.assertIn("Direct Object Marker", dom)

    def test_bilingual_book_aliases(self):
        self.assertEqual(normalize_book_key("创世记"), "gen")
        self.assertEqual(normalize_book_key("Romans"), "rom")
        self.assertEqual(normalize_book_key("罗"), "rom")
        self.assertEqual(normalize_book_key("以弗所书"), "eph")

    def test_cuv_book_abbreviations_for_core_and_extended_books(self):
        self.assertEqual(OT_BOOKS["gen"][2], "gn")
        self.assertEqual(OT_BOOKS["ps"][2], "sl")
        self.assertEqual(NT_BOOKS["rom"][2], "rm")
        self.assertEqual(NT_BOOKS["acts"][2], "atos")
        self.assertEqual(NT_BOOKS["eph"][2], "ef")
        self.assertEqual(NT_BOOKS["rev"][2], "ap")

    def test_hallucination_benchmark_dry_run_and_scorer(self):
        dry = run_benchmark(dry_run=True)
        self.assertEqual(dry["mode"], "dry_run")
        self.assertEqual(dry["cases_loaded"], len(BENCHMARK_CASES))
        scored = score_response(
            BENCHMARK_CASES[1],
            "In Rom 1:4, Christ is eternal Son (v. 3) installed via enthronement as Son of God in power.",
        )
        self.assertEqual(scored["coverage_score"], 1.0)

    def test_hallucination_scorer_flags_missing_guardrails(self):
        scored = score_response(
            BENCHMARK_CASES[0],
            "Paul is definitely making a clever Pharisee wordplay here.",
        )
        self.assertLess(scored["coverage_score"], 0.5)


if __name__ == "__main__":
    unittest.main()
