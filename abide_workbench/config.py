"""Configuration loader with local override support (`config.local.json`)."""

import json
import os
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_CONFIG: Dict[str, Any] = {
    "sqlite_fts_path": str(REPO_ROOT / "data" / "library_fts.sqlite"),
    "book_directories": [str(REPO_ROOT / "data" / "books")],
    "morphhb_wlc_dir": str(REPO_ROOT / "data" / "original_raw" / "morphhb" / "wlc"),
    "sblgnt_dir": str(REPO_ROOT / "data" / "original_raw" / "sblgnt"),
    "lxx_morph_dir": str(REPO_ROOT / "data" / "original_raw" / "lxx" / "data" / "morph-morpheus"),
    "cuv_json_path": "",
    "logos_catalog_csv": "",
    "server_host": "127.0.0.1",
    "server_port": 8787,
    "llm_audit": {
        "provider": "xai",
        "base_url": "https://api.x.ai/v1",
        "model": "grok-4",
        "api_key_env": "XAI_API_KEY",
    },
}


def load_config(config_path: str | None = None) -> Dict[str, Any]:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    candidates = []
    if config_path:
        candidates.append(Path(config_path))
    else:
        env_path = os.environ.get("ABIDE_CONFIG")
        if env_path:
            candidates.append(Path(env_path))
        candidates.append(REPO_ROOT / "config.local.json")
        candidates.append(REPO_ROOT / "config.example.json")

    for path in candidates:
        if path.exists():
            with open(path, encoding="utf-8") as f:
                loaded = json.load(f)
            for k, v in loaded.items():
                if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                    cfg[k].update(v)
                else:
                    cfg[k] = v
            cfg["_loaded_from"] = str(path)
            break
    return cfg
