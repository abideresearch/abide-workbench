# Abide Workbench

[Open the explorer](https://abideresearch.pages.dev/explorer) · [Abide Lab tools](https://abidelab.ai.studio) · [Read the Romans 1:1–7 study](https://abideresearch.pages.dev/samples/romans-1-1-7) · [Run locally](#quick-start) · [Abide Research](https://github.com/abideresearch)

[![CI](https://github.com/abideresearch/abide-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/abideresearch/abide-workbench/actions/workflows/ci.yml)
[![License: Source-Available](https://img.shields.io/badge/License-Source--Available%20(Non--Commercial)-C9A458.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-0E1E38.svg)](https://www.python.org/)

Study Biblical Hebrew and Koine Greek, search a personal reference library, and check the sources behind an AI-generated answer. The browser demo covers selected passages. The Python workbench runs locally with texts and reference works you supply.

## What you can do

| Task | How it works |
| --- | --- |
| Inspect a word | Compare morphology in the Hebrew Bible, Greek New Testament and Septuagint using configured datasets. |
| Locate a passage | Search a local SQLite FTS5 index with BM25 ranking. Search itself requires no model API calls. |
| Review a citation | Collect excerpts and source locations in the context basket. Compare each claim with the original edition before citing it. |
| Evaluate a model | Inspect the audit rubric offline or run a live evaluation through a configured provider. |

The local search and the live model audit have different privacy boundaries. A live run sends prompts to the provider and may incur API charges. Keep credentials, local paths and private texts out of Git.

## Quick Start

### 1. Clone & Run Unit Tests (Zero External Dependencies)
```bash
git clone https://github.com/abideresearch/abide-workbench.git
cd abide-workbench
python3 -m unittest discover -s tests -v
```

### 2. Configure Local Paths
Copy `config.example.json` to `config.local.json` (git-ignored) and point it to your open-source `morphhb` / `sblgnt` / `lxx` directories and optional local SQLite FTS5 index:
```bash
cp config.example.json config.local.json
```

### 3. Launch the Local Research Workbench
```bash
python3 -m abide_workbench.server
# Opens on http://127.0.0.1:8787
```

### 4. Inspect or run the audit

Offline by default, even with a configured key. The score measures keyword coverage only. A negated claim can match every keyword. A human must review meaning, attribution and source location. Do not add licensed excerpts to test fixtures.
```bash
# Dry-run rubric inspection (no API key required)
python3 -m abide_workbench.hallucination_audit --dry-run

# Live evaluation against xAI Grok API
# Set XAI_API_KEY privately in your environment before the live run.
python3 -m abide_workbench.hallucination_audit --live
```

---

## Live Preview & Screenshots

- **Interactive Web Explorer (`Romans 1:1–17`, `Genesis 1:1–28`, `Genesis 3:1–15`)**:  
  [https://abideresearch.pages.dev/explorer](https://abideresearch.pages.dev/explorer)

![Live Interactive Explorer Preview](docs/images/explorer_preview.png)

---

## Roadmap

- [x] Offline Hebrew (OSHB) & Greek (MorphGNT) morphological decoding engine with unit tests & GitHub Actions CI
- [x] Local 4-tab Web Workbench (`127.0.0.1:8787`) with BM25 FTS5 retrieval and Grounded AI Context Basket
- [x] Zero-backend Cloudflare Pages live explorer (`abideresearch.pages.dev/explorer`)
- [ ] Expand hallucination benchmark suite from 4 core cruxes to **50+ OT/NT philological & citation-verification test cases** benchmarked across **Grok 4 / Grok Ultra** vs. Claude & Gemini
- [ ] Add interactive **Grok API BYOK (Bring Your Own Key)** live audit pane inside the local workbench for automated draft fact-checking
- [ ] Release bilingual (EN / Traditional ZH / Simplified ZH) CLI exporter for Turabian / SBL-formatted `.docx` & PDF research dossiers

---

## Licensing, Open-Core Boundary & Copyright Integrity

- **Source-Available Core (This Repository)**: Licensed under the [Abide Research Source-Available Non-Commercial License v1.0](LICENSE) — free to inspect, run locally for personal academic study, and verify benchmarks; **all commercial, hosted web/SaaS, and redistribution rights are reserved**.
- **Proprietary Commercial Platform**: Advanced bilingual exegetical dossiers, expanded 50+ theological hallucination audit rubrics, sermon/study workflow pipelines, and the upcoming hosted Abide Research web platform remain closed-source and proprietary to Abide Research.
- **Datasets**: This repository contains **zero copyrighted books, commentaries, or third-party publications**. Third-party texts and datasets retain their own licenses: Open Scriptures Hebrew Bible (CC BY 4.0), [MorphGNT parsing and lemmas](https://github.com/morphgnt/sblgnt) (J. K. Tauber, CC BY-SA 3.0), [SBLGNT Greek text](https://sblgnt.com/) (M. W. Holmes, CC BY 4.0), and 1919 Chinese Union Version (Public Domain).
- **Independence**: Abide Research is an independent digital humanities project and is not affiliated with or endorsed by any seminary, Bible software vendor, or publisher.
