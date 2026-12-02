"""Turn the Lead Engine's 'due today' list into one short text message."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Dict, List

TIER_ICON = {"hot": "🔥", "warm": "🟡", "cold": "🔵"}
MAX_PEOPLE = 8  # keep it readable on a lock screen


def lead_engine_dir() -> Path:
    return Path(os.getenv("LEAD_ENGINE_DIR", Path.home() / "Desktop" / "nyc-lead-engine")).expanduser()


def load_due() -> List[Dict[str, Any]]:
    """Ask the Lead Engine who's due, using its own scoring rules.

    Importing the Lead Engine (instead of re-querying its database here)
    means there's one source of truth for scores and follow-up timing.
    """
    root = lead_engine_dir()
    db_path = Path(os.getenv("LEADS_DB", root / "leads.db"))
    if not (root / "leads" / "db.py").exists():
        raise FileNotFoundError(f"Lead Engine not found at {root}. Set LEAD_ENGINE_DIR.")
    if not db_path.exists():
        raise FileNotFoundError(f"No Lead Engine database at {db_path}. Add a client first.")
    sys.path.insert(0, str(root))
    from leads.db import DB  # noqa: E402

    return DB(db_path).today_list()


def format_brief(due: List[Dict[str, Any]], name: str = "") -> str:
    hi = f"Morning{', ' + name if name else ''}."
    if not due:
        return f"{hi} Nobody's due for a follow-up today. Good day to prospect."

    hot = sum(1 for d in due if d.get("tier") == "hot")
    head = f"{hi} {len(due)} to follow up today" + (f", {hot} hot" if hot else "") + ":"
    lines = [head, ""]
    for d in due[:MAX_PEOPLE]:
        icon = TIER_ICON.get(d.get("tier", ""), "•")
        late = f", {d['days_overdue']}d late" if d.get("days_overdue") else ""
        contact = d.get("phone") or d.get("email") or "no contact info"
        lines.append(f"{icon} {d['name']} ({d.get('stage', '')}{late}) {contact}")
    if len(due) > MAX_PEOPLE:
        lines.append(f"+ {len(due) - MAX_PEOPLE} more in the Lead Engine")
    return "\n".join(lines)
