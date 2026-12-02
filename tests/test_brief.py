import sys

import pytest

from morning_brief import brief
from morning_brief.brief import MAX_PEOPLE, format_brief


def person(name, tier="hot", stage="showing", overdue=0, phone="212-555-0100", email=""):
    return {"name": name, "tier": tier, "stage": stage, "days_overdue": overdue, "phone": phone, "email": email}


def test_nobody_due():
    assert "Nobody's due" in format_brief([], "Danny")
    assert format_brief([]).startswith("Morning.")


def test_lines_and_header():
    text = format_brief([person("Maya", overdue=2), person("Jo", tier="warm", stage="new", phone="", email="jo@x.com")], "Danny")
    lines = text.splitlines()
    assert lines[0] == "Morning, Danny. 2 to follow up today, 1 hot:"
    assert lines[2] == "🔥 Maya (showing, 2d late) 212-555-0100"
    assert lines[3] == "🟡 Jo (new) jo@x.com"


def test_long_list_is_capped():
    text = format_brief([person(f"P{i}", tier="cold") for i in range(12)])
    assert f"+ {12 - MAX_PEOPLE} more" in text
    assert "hot" not in text.splitlines()[0]
    assert len(text.splitlines()) == 2 + MAX_PEOPLE + 1


def test_missing_contact_info():
    assert "no contact info" in format_brief([person("Ghost", phone="")])


def test_load_due_uses_lead_engine(tmp_path, monkeypatch):
    # a stand-in Lead Engine with the same shape as the real one
    pkg = tmp_path / "leads"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "db.py").write_text(
        "class DB:\n"
        "    def __init__(self, path): self.path = path\n"
        "    def today_list(self): return [{'name': 'From Lead Engine', 'tier': 'hot'}]\n")
    (tmp_path / "leads.db").write_text("")
    monkeypatch.setenv("LEAD_ENGINE_DIR", str(tmp_path))
    monkeypatch.delenv("LEADS_DB", raising=False)
    monkeypatch.delitem(sys.modules, "leads", raising=False)
    monkeypatch.delitem(sys.modules, "leads.db", raising=False)
    monkeypatch.setattr(sys, "path", list(sys.path))
    assert brief.load_due()[0]["name"] == "From Lead Engine"


def test_load_due_helpful_errors(tmp_path, monkeypatch):
    monkeypatch.setenv("LEAD_ENGINE_DIR", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="Lead Engine not found"):
        brief.load_due()
    (tmp_path / "leads").mkdir()
    (tmp_path / "leads" / "db.py").write_text("")
    with pytest.raises(FileNotFoundError, match="Add a client first"):
        brief.load_due()
