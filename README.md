# Abide Workbench

[![CI](https://github.com/abideresearch/abide-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/abideresearch/abide-workbench/actions/workflows/ci.yml)
[![License: Source-Available](https://img.shields.io/badge/License-Source--Available%20(Non--Commercial)-C9A458.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-0E1E38.svg)](https://www.python.org/)
[![Live Explorer](https://img.shields.io/badge/Live%20Demo-abideresearch.pages.dev%2Fexplorer-0E1E38.svg)](https://abideresearch.pages.dev/explorer)

**Source-available core of Abide Research — a local-first philological workbench & citation-grounded AI hallucination audit suite for Biblical Hebrew, Koine Greek, and humanities research.**

> **Live Browser Demo (Zero-Backend):** [abideresearch.pages.dev/explorer](https://abideresearch.pages.dev/explorer) — Interactive Hebrew (WLC/OSHB) & Greek (SBLGNT/MorphGNT) morphological explorer with real-time AI exegetical fallacy guardrails.  
> **Flagship Bilingual Research Dossier:** [Romans 1:1–7 Exegetical Synthesis & AI Audit](https://abideresearch.pages.dev/samples/romans-1-1-7)

---

## Why This Exists

Frontier LLMs dramatically accelerate humanities and theological research—but left ungrounded, they routinely:
1. **Fabricate scholarly citations & page numbers** in commentaries and journals;
2. **Commit classic philological fallacies** (e.g., Carson's root/etymological fallacies or mechanical aspect over-reading);
3. **Flatten complex Greek/Hebrew syntax** (e.g., misattaching prepositional modifiers in Rom 1:4 or conflating Hebrew *wayyiqtol* narrative chains).

**Abide Workbench** solves this with a **local-first, zero-token retrieval & verification architecture**:
- Decodes **Open Scriptures Hebrew Bible (OSHB/WLC)**, **MorphGNT/SBLGNT**, and **Swete Septuagint (LXX)** morphology offline in milliseconds;
- Indexes a researcher's own legally owned EPUB/PDF/DOCX/RTF reference volumes into a local **SQLite FTS5 + BM25** database (consuming **0 LLM tokens** during search);
- Exports strictly verified, locator-tagged context packets (**AI Context Basket**) to feed frontier models like **xAI Grok** with 90%+ lower token overhead and verifiable citations;
- Includes a pluggable **Multi-Model Exegetical Hallucination Benchmark (`hallucination_audit.py`)** pre-configured for **xAI Grok API (`https://api.x.ai/v1`)**.

---

## Architecture

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                     Abide Workbench (Localhost Web UI)                  │
│  [1] Hebrew/Greek/LXX Parser  [2] FTS5 Library Search  [3] AI Basket    │
└───────────────┬──────────────────────────┬──────────────────────────────┘
                │                          │
                ▼                          ▼
┌──────────────────────────────┐  ┌───────────────────────────────────────┐
│ Open Primary Text Datasets   │  │ Private Local SQLite FTS5 Index       │
│ • OSHB / WLC (39 OT books)   │  │ • User's own local EPUB/PDF/DOCX/RTF  │
│ • SBLGNT / MorphGNT (27 NT)  │  │ • BM25 ranking + exact page locators  │
│ • Swete LXX + Morpheus       │  │ • 0 cloud upload · 0 search tokens    │
└──────────────────────────────┘  └───────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│        Hallucination Benchmark Harness (`hallucination_audit.py`)       │
│  OpenAI-Compatible Client -> xAI Grok API (`api.x.ai/v1`) / Multi-LLM   │
│  Rubric: Morphological accuracy · Fallacy detection · Citation fidelity │
└─────────────────────────────────────────────────────────────────────────┘
```

---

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

### 4. Run the Exegetical Hallucination Audit (xAI Grok API Ready)
```bash
# Dry-run rubric inspection (no API key required)
python3 -m abide_workbench.hallucination_audit --dry-run

# Live evaluation against xAI Grok API
export XAI_API_KEY="your-xai-api-key"
python3 -m abide_workbench.hallucination_audit
```

---

## Live Preview & Screenshots

- **Interactive Web Explorer (`Romans 1:1–17`, `Genesis 1:1–28`, `Genesis 3:1–15`)**:  
  [https://abideresearch.pages.dev/explorer](https://abideresearch.pages.dev/explorer)

![Live Interactive Explorer Preview](docs/images/explorer_preview.png)

---

## Roadmap (xAI Grok & Grok Build Integration)

- [x] Offline Hebrew (OSHM) & Greek (MorphGNT) morphological decoding engine with unit tests & GitHub Actions CI
- [x] Local 4-tab Web Workbench (`127.0.0.1:8787`) with BM25 FTS5 retrieval and Grounded AI Context Basket
- [x] Zero-backend Cloudflare Pages live explorer (`abideresearch.pages.dev/explorer`)
- [ ] Expand hallucination benchmark suite from 4 core cruxes to **50+ OT/NT philological & citation-verification test cases** benchmarked across **Grok 4 / Grok Ultra** vs. Claude & Gemini
- [ ] Add interactive **Grok API BYOK (Bring Your Own Key)** live audit pane inside the local workbench for automated draft fact-checking
- [ ] Release bilingual (EN / Traditional ZH / Simplified ZH) CLI exporter for Turabian / SBL-formatted `.docx` & PDF research dossiers

---

## Licensing, Open-Core Boundary & Copyright Integrity

- **Source-Available Core (This Repository)**: Licensed under the [Abide Research Source-Available Non-Commercial License v1.0](LICENSE) — free to inspect, run locally for personal academic study, and verify benchmarks; **all commercial, hosted web/SaaS, and redistribution rights are reserved**.
- **Proprietary Commercial Platform**: Advanced bilingual exegetical dossiers, expanded 50+ theological hallucination audit rubrics, sermon/study workflow pipelines, and the upcoming hosted Abide Research web platform remain closed-source and proprietary to Abide Research.
- **Datasets**: This repository contains **zero copyrighted books, commentaries, or third-party publications**. Live browser demos strictly use openly licensed critical texts: Open Scriptures Hebrew Bible (CC BY 4.0), MorphGNT/SBLGNT (CC BY-SA 4.0), and 1919 Chinese Union Version (Public Domain).
- **Independence**: Abide Research is an independent digital humanities project and is not affiliated with or endorsed by any seminary, Bible software vendor, or publisher.
