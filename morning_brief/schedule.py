"""Run the brief every morning using macOS launchd.

launchd is the Mac's built-in scheduler. Unlike cron, if the laptop was
asleep at the scheduled time it runs the job as soon as the Mac wakes up.
"""

from __future__ import annotations

import plistlib
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, Optional

LABEL = "com.morningbrief.daily"


def plist_path(home: Optional[Path] = None) -> Path:
    return (home or Path.home()) / "Library" / "LaunchAgents" / f"{LABEL}.plist"


def parse_time(at: str) -> Dict[str, int]:
    try:
        hour, minute = (int(x) for x in at.split(":"))
    except ValueError:
        raise ValueError("Use 24-hour HH:MM, e.g. 08:00")
    if not (0 <= hour < 24 and 0 <= minute < 60):
        raise ValueError("Use 24-hour HH:MM, e.g. 08:00")
    return {"Hour": hour, "Minute": minute}


def build_plist(at: str, to: str, project_dir: Path, env: Dict[str, str]) -> Dict:
    log = project_dir / "morning-brief.log"
    return {
        "Label": LABEL,
        "ProgramArguments": [sys.executable, "-m", "morning_brief", "send", "--to", to],
        "WorkingDirectory": str(project_dir),
        "EnvironmentVariables": env,
        "StartCalendarInterval": parse_time(at),
        "StandardOutPath": str(log),
        "StandardErrorPath": str(log),
    }


def install(at: str, to: str, project_dir: Path, env: Dict[str, str],
            home: Optional[Path] = None, run: Callable = subprocess.run) -> Path:
    path = plist_path(home)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        run(["launchctl", "unload", str(path)], capture_output=True)
    with open(path, "wb") as f:
        plistlib.dump(build_plist(at, to, project_dir, env), f)
    run(["launchctl", "load", str(path)], check=True)
    return path


def uninstall(home: Optional[Path] = None, run: Callable = subprocess.run) -> bool:
    path = plist_path(home)
    if not path.exists():
        return False
    run(["launchctl", "unload", str(path)], capture_output=True)
    path.unlink()
    return True
