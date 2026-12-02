"""Send a text through the Mac's Messages app (free, no extra accounts).

The message and number are passed to AppleScript as arguments, never pasted
into the script text, so quotes or symbols in a client's name can't break
or change the script.
"""

from __future__ import annotations

import re
import subprocess
from typing import Callable, List

SCRIPT = [
    "on run argv",
    "set msg to item 1 of argv",
    "set target to item 2 of argv",
    'tell application "Messages"',
    "set svc to 1st account whose service type = iMessage",
    "send msg to participant target of svc",
    "end tell",
    "end run",
]


class SendError(RuntimeError):
    pass


def normalize_us_number(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 10:
        digits = "1" + digits
    if len(digits) != 11 or not digits.startswith("1"):
        raise ValueError(f"Expected a US phone number, got {raw!r}")
    return "+" + digits


def build_command(message: str, to: str) -> List[str]:
    cmd = ["osascript"]
    for line in SCRIPT:
        cmd += ["-e", line]
    return cmd + [message, normalize_us_number(to)]


def send(message: str, to: str, run: Callable = subprocess.run) -> None:
    result = run(build_command(message, to), capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        raise SendError(
            "Messages couldn't send. Make sure you're signed in to iMessage on this Mac "
            f"and Terminal is allowed to control Messages. ({result.stderr.strip()})"
        )
