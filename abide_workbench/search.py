"""Zero-token local SQLite FTS5 full-text library search & Logos CSV deep-link radar."""

from __future__ import annotations

import csv
import os
import sqlite3
from typing import Any, Dict, List

_LOGOS_CACHE: List[Dict[str, str]] | None = None


def _index_reader(path):
    """Read a live index in ro mode. Only sealed snapshots use immutable."""
    from pathlib import Path
    import os
    p = Path(path).resolve()
    uri = p.as_uri() + "?mode=ro"
    if not os.access(p.parent, os.W_OK) and not any(Path(str(p)+x).exists() for x in ("-wal", "-journal", "-shm")):
        uri += "&immutable=1"
    return sqlite3.connect(uri, uri=True)


def search_local_fts(cfg: Dict[str, Any], query: str, category: str = "", limit: int = 12) -> Dict[str, Any]:
    db_path = cfg.get("sqlite_fts_path", "")
    if not db_path or not os.path.exists(db_path):
        return {"query": query, "total_books": 0, "total_chunks": 0, "results": [], "note": "SQLite FTS5 index not found yet."}

    conn = _index_reader(db_path)
    try:
        total_books = conn.execute("SELECT COUNT(DISTINCT book_title) FROM chunks_fts").fetchone()[0]
        total_chunks = conn.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()[0]
        sql = """
            SELECT book_title, category, locator,
                   snippet(chunks_fts, 3, '<mark>', '</mark>', ' … ', 42)
            FROM chunks_fts
            WHERE chunks_fts MATCH ?
        """
        params: List[Any] = [query]
        if category:
            sql += " AND category LIKE ?"
            params.append(f"%{category}%")
        sql += " ORDER BY bm25(chunks_fts) LIMIT ?"
        params.append(limit)
        rows = conn.execute(sql, params).fetchall()
        results = [
            {"book": b, "category": c, "locator": l, "snippet": s}
            for b, c, l, s in rows
        ]
        return {
            "query": query,
            "total_books": total_books,
            "total_chunks": total_chunks,
            "results": results,
        }
    except sqlite3.OperationalError as exc:
        return {"query": query, "results": [], "error": f"FTS query syntax error: {exc}"}
    finally:
        conn.close()


def search_logos_catalog(cfg: Dict[str, Any], query: str, limit: int = 25) -> Dict[str, Any]:
    global _LOGOS_CACHE
    csv_path = cfg.get("logos_catalog_csv", "")
    if not csv_path or not os.path.exists(csv_path):
        return {"configured": False, "total_volumes": 0, "results": []}

    if _LOGOS_CACHE is None:
        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            _LOGOS_CACHE = list(csv.DictReader(f))

    terms = [t.lower() for t in query.strip().split() if t.strip()]
    hits = []
    for row in _LOGOS_CACHE:
        blob = " ".join([
            row.get("Title", ""),
            row.get("Authors", ""),
            row.get("Series", ""),
            row.get("Subjects", ""),
            row.get("ResourceId", ""),
        ]).lower()
        if all(t in blob for t in terms):
            rid = row.get("ResourceId", "")
            # Build official Logos desktop URI deep-link (e.g., logosres:nigtcro)
            slug = rid.split(":", 1)[1].lower() if ":" in rid else rid.lower()
            hits.append({
                "resource_id": rid,
                "title": row.get("Title", ""),
                "authors": row.get("Authors", ""),
                "series": row.get("Series", ""),
                "languages": row.get("Languages", ""),
                "logos_uri": f"logosres:{slug}" if slug else "",
            })
            if len(hits) >= limit:
                break

    return {
        "configured": True,
        "total_volumes": len(_LOGOS_CACHE),
        "query": query,
        "results": hits,
    }
