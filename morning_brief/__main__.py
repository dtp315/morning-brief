"""Text yourself the Lead Engine's follow-up list every morning.

  python -m morning_brief preview                 print today's text, send nothing
  python -m morning_brief send --to 5165551234    send it now
  python -m morning_brief schedule --to 5165551234 --at 08:00
  python -m morning_brief unschedule

Set MORNING_BRIEF_NAME to change the greeting, and LEAD_ENGINE_DIR if the
Lead Engine isn't in ~/Desktop/nyc-lead-engine.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from morning_brief import imessage, schedule
from morning_brief.brief import format_brief, lead_engine_dir, load_due


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="morning_brief", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preview")
    s = sub.add_parser("send")
    s.add_argument("--to", default=os.getenv("MORNING_BRIEF_TO", ""))
    sc = sub.add_parser("schedule")
    sc.add_argument("--to", required=True)
    sc.add_argument("--at", default="08:00")
    sub.add_parser("unschedule")
    args = p.parse_args(argv)

    name = os.getenv("MORNING_BRIEF_NAME", "")
    try:
        if args.cmd == "preview":
            print(format_brief(load_due(), name))
        elif args.cmd == "send":
            if not args.to:
                p.error("send needs --to PHONE (or set MORNING_BRIEF_TO)")
            imessage.send(format_brief(load_due(), name), args.to)
            print("Sent.")
        elif args.cmd == "schedule":
            imessage.normalize_us_number(args.to)  # fail now, not at 8am
            env = {"LEAD_ENGINE_DIR": str(lead_engine_dir())}
            if name:
                env["MORNING_BRIEF_NAME"] = name
            path = schedule.install(args.at, args.to, Path.cwd(), env)
            print(f"Scheduled daily at {args.at}. ({path})")
        elif args.cmd == "unschedule":
            print("Unscheduled." if schedule.uninstall() else "Nothing was scheduled.")
    except (FileNotFoundError, ValueError, imessage.SendError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
