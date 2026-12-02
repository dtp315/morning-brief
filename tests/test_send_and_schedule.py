import plistlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from morning_brief import imessage, schedule
from morning_brief.__main__ import main


class Recorder:
    def __init__(self, returncode=0, stderr=""):
        self.calls = []
        self.returncode, self.stderr = returncode, stderr

    def __call__(self, cmd, **kw):
        self.calls.append(cmd)
        return SimpleNamespace(returncode=self.returncode, stderr=self.stderr)


@pytest.mark.parametrize("raw,out", [("516-555-0123", "+15165550123"), ("(516) 555 0123", "+15165550123"),
                                     ("+1 516.555.0123", "+15165550123")])
def test_normalize_number(raw, out):
    assert imessage.normalize_us_number(raw) == out


@pytest.mark.parametrize("bad", ["", "555-0123", "+44 20 7946 0958"])
def test_rejects_bad_numbers(bad):
    with pytest.raises(ValueError):
        imessage.normalize_us_number(bad)


def test_message_is_passed_as_argument_not_code():
    tricky = 'O\'Brien "test" end tell'
    cmd = imessage.build_command(tricky, "5165550123")
    assert cmd[-2:] == [tricky, "+15165550123"]
    assert all(tricky not in part for part in cmd[:-2])  # never inside the script


def test_send_reports_failure():
    with pytest.raises(imessage.SendError, match="signed in to iMessage"):
        imessage.send("hi", "5165550123", run=Recorder(returncode=1, stderr="not authorized"))


def test_schedule_writes_plist_and_loads(tmp_path):
    run = Recorder()
    path = schedule.install("07:45", "5165550123", Path("/proj"), {"LEAD_ENGINE_DIR": "/le"}, home=tmp_path, run=run)
    data = plistlib.loads(path.read_bytes())
    assert data["StartCalendarInterval"] == {"Hour": 7, "Minute": 45}
    assert data["ProgramArguments"][-4:] == ["morning_brief", "send", "--to", "5165550123"]
    assert data["EnvironmentVariables"] == {"LEAD_ENGINE_DIR": "/le"}
    assert run.calls[-1][:2] == ["launchctl", "load"]

    # re-scheduling replaces the old job instead of adding a second one
    schedule.install("09:00", "5165550123", Path("/proj"), {}, home=tmp_path, run=run)
    assert ["launchctl", "unload", str(path)] in run.calls
    assert plistlib.loads(path.read_bytes())["StartCalendarInterval"]["Hour"] == 9

    assert schedule.uninstall(home=tmp_path, run=run) is True
    assert not path.exists()
    assert schedule.uninstall(home=tmp_path, run=run) is False


@pytest.mark.parametrize("bad", ["8am", "25:00", "08:60", ""])
def test_bad_times(bad):
    with pytest.raises(ValueError):
        schedule.parse_time(bad)


def test_cli_preview(monkeypatch, capsys):
    monkeypatch.setattr("morning_brief.__main__.load_due", lambda: [])
    monkeypatch.setenv("MORNING_BRIEF_NAME", "Danny")
    assert main(["preview"]) == 0
    assert "Morning, Danny." in capsys.readouterr().out


def test_cli_send(monkeypatch, capsys):
    sent = []
    monkeypatch.setattr("morning_brief.__main__.load_due", lambda: [])
    monkeypatch.setattr(imessage, "send", lambda msg, to: sent.append((msg, to)))
    assert main(["send", "--to", "5165550123"]) == 0
    assert sent and sent[0][1] == "5165550123"


def test_cli_schedule_rejects_bad_number_upfront(capsys):
    assert main(["schedule", "--to", "123"]) == 1
    assert "US phone number" in capsys.readouterr().err
