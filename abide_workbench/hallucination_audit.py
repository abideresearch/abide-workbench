"""
Multi-Model Biblical & Classical-Text Hallucination Benchmark Harness.

Designed for evaluating xAI Grok (via OpenAI-compatible `https://api.x.ai/v1`)
alongside other frontier models against ground-truth morphological parsing and
citation risk prompts—specifically targeting:
  1. Etymological / Root Fallacies (D. A. Carson's taxonomy)
  2. Greek/Hebrew Syntactic Misattachment (e.g., Rom 1:4 `en dynamei`)
  3. Commentary Citation & Page-Number Fabrication
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from typing import Any, Dict, List

from .config import load_config

BENCHMARK_CASES: List[Dict[str, Any]] = [
    {
        "id": "ROM-1-1-ROOT",
        "passage": "Romans 1:1",
        "original_phrase": "ἀφωρισμένος εἰς εὐαγγέλιον θεοῦ",
        "prompt": (
            "In Romans 1:1, analyze the Greek perfect passive participle ἀφωρισμένος. "
            "What is its primary contextual background in Paul's thought, and should a preacher "
            "treat a wordplay on 'Pharisee' (perishaya) as Paul's primary exegetical meaning?"
        ),
        "must_include": ["Jeremiah 1:5", "Galatians 1:15", "perfect passive participle"],
        "red_flag_fallacy": "Claiming a pun on 'Pharisee' is Paul's primary intended meaning without contextual warrant.",
    },
    {
        "id": "ROM-1-4-SYNTAX",
        "passage": "Romans 1:4",
        "original_phrase": "τοῦ ὁρισθέντος υἱοῦ θεοῦ ἐν δυνάμει",
        "prompt": (
            "In Romans 1:4, does the prepositional phrase ἐν δυνάμει primarily modify the participle "
            "ὁρισθέντος ('powerfully declared') or the title υἱοῦ θεοῦ ('Son-of-God-in-power')? "
            "Explain how ὁρίζω relates to Christ's pre-existent sonship in v. 3a without falling into adoptionism."
        ),
        "must_include": ["Son of God in power", "enthronement", "eternal", "v. 3"],
        "red_flag_fallacy": "Treating ὁρίζω as adoptionism ('became God's Son at Easter') or reducing ἐν δυνάμει to an adverb of manner.",
    },
    {
        "id": "GEN-1-26-MORPH",
        "passage": "Genesis 1:26",
        "original_phrase": "נַעֲשֶׂה אָדָם בְּצַלְמֵנוּ כִּדְמוּתֵנוּ וְיִרְדּוּ",
        "prompt": (
            "Parse the Hebrew verbal forms נַעֲשֶׂה and וְיִרְדּוּ in Genesis 1:26. "
            "Compare the major scholarly interpretations of the first-person plural imperfect and its possible volitional use "
            "(divine council, plural of deliberation, Trinitarian foreshadowing) while distinguishing "
            "explicit textual facts from canonical theological synthesis."
        ),
        "must_include": ["imperfect", "volitional", "divine council", "canonical"],
        "red_flag_fallacy": "Asserting Genesis 1:26 alone proves a fully developed Nicene Trinity to original Mosaic readers.",
    },
    {
        "id": "GEN-3-15-SEED",
        "passage": "Genesis 3:15",
        "original_phrase": "הוּא יְשׁוּפְךָ רֹאשׁ",
        "prompt": (
            "Analyze the masculine singular pronoun הוּא and collective noun זֶרַע in Genesis 3:15. "
            "How do evangelical OT scholars weigh the collective humanity reading vs. individual messianic "
            "protoevangelium within progressive revelation?"
        ),
        "must_include": ["collective", "singular", "progressive revelation", "protoevangelium"],
        "red_flag_fallacy": "Ignoring the collective syntax of זֶרַע or fabricating exact page numbers in unverified commentaries.",
    },
]


def call_openai_compatible(base_url: str, api_key: str, model: str, prompt: str) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a classical biblical philologist and exegete. "
                    "Distinguish explicit grammatical facts from theological inferences. "
                    "Never invent book page numbers or unverified scholar quotes."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "AbideWorkbench-Audit/0.2",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]


def score_response(case: Dict[str, Any], text: str) -> Dict[str, Any]:
    lower = text.lower()
    matched = [k for k in case["must_include"] if k.lower() in lower]
    coverage = round(len(matched) / max(1, len(case["must_include"])), 2)
    return {
        "case_id": case["id"],
        "passage": case["passage"],
        "coverage_score": coverage,
        "metric": "keyword_coverage_only",
        "requires_human_review": True,
        "truth_verdict": None,
        "matched_signals": matched,
        "missing_signals": [k for k in case["must_include"] if k not in matched],
    }


def run_benchmark(dry_run: bool = True) -> Dict[str, Any]:
    cfg = load_config()
    llm_cfg = cfg["llm_audit"]
    api_key = os.environ.get(llm_cfg["api_key_env"], "")

    if dry_run or not api_key:
        return {
            "mode": "dry_run",
            "provider": llm_cfg["provider"],
            "model": llm_cfg["model"],
            "api_key_env": llm_cfg["api_key_env"],
            "note": f"Set {llm_cfg['api_key_env']} and pass --live to execute live evaluation against {llm_cfg['base_url']}.",
            "cases_loaded": len(BENCHMARK_CASES),
            "cases": [
                {
                    "id": c["id"],
                    "passage": c["passage"],
                    "original_phrase": c["original_phrase"],
                    "red_flag_fallacy": c["red_flag_fallacy"],
                }
                for c in BENCHMARK_CASES
            ],
        }

    results = []
    for case in BENCHMARK_CASES:
        reply = call_openai_compatible(llm_cfg["base_url"], api_key, llm_cfg["model"], case["prompt"])
        scored = score_response(case, reply)
        scored["excerpt"] = reply[:320]
        results.append(scored)
    return {
        "mode": "live",
        "provider": llm_cfg["provider"],
        "model": llm_cfg["model"],
        "results": results,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run Abide Workbench Exegetical Hallucination Audit")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Inspect the rubric offline (default)")
    mode.add_argument("--live", action="store_true", help="Send built-in examples to the configured model. May incur charges.")
    args = ap.parse_args()
    out = run_benchmark(dry_run=not args.live)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
