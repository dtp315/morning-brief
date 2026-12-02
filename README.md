# Morning Brief

![tests](https://github.com/dtp315/morning-brief/actions/workflows/ci.yml/badge.svg)

A text on my phone every morning with who I need to follow up with today, pulled from my [NYC Lead Engine](https://github.com/dtp315/nyc-lead-engine).

```
Morning, Danny. 6 to follow up today, 3 hot:

🔥 Maya Chen (showing, 1d late) 212-555-0141
🔥 Robert Klein (offer, 7d late) 646-555-0102
🔥 Jordan Ellis (new, 2d late) 917-555-0177
🟡 Marcus Webb (new, 5d late) marcus.w@example.com
🟡 Sam & Priya Patel (contacted, 5d late) patels@example.com
🔵 Alicia Gomez (contacted, 15d late) 347-555-0190
```
<sub>Sample clients, not real people.</sub>

## Why

The Lead Engine knows who's due for a follow-up, but only if I open it. A dashboard you have to remember to check doesn't help much. A text that's waiting when I wake up does.

## How it works

1. **Reads the list** by importing the Lead Engine's own code, not by querying its database separately, so there's one source of truth for scores and follow-up timing.
2. **Formats one short message**, hottest leads first, capped at 8 people so it fits on a lock screen.
3. **Sends it through iMessage** using the Mac's Messages app via AppleScript. It's free and needs no Twilio account or API keys. The message and phone number are passed to AppleScript as *arguments*, never pasted into the script, so a client name with quotes in it can't break the script.
4. **Runs every morning** using `launchd`, the Mac's built-in scheduler. Unlike cron, if the laptop is asleep at 8:00 it runs as soon as it wakes up.

## Setup (macOS)

Requires Python 3.9+, the [Lead Engine](https://github.com/dtp315/nyc-lead-engine) with at least one client, and iMessage signed in on the Mac.

```bash
git clone https://github.com/dtp315/morning-brief.git
cd morning-brief
python3 -m venv .venv && source .venv/bin/activate

export MORNING_BRIEF_NAME=Danny            # greeting (optional)
export LEAD_ENGINE_DIR=~/Desktop/nyc-lead-engine   # only if it lives elsewhere

python -m morning_brief preview                       # see today's text, sends nothing
python -m morning_brief send --to 5165551234          # send it now
python -m morning_brief schedule --to 5165551234 --at 08:00
python -m morning_brief unschedule
```

The first send asks permission for Terminal to control Messages. Click OK. Run `schedule` from inside the project folder. Logs go to `morning-brief.log`.

## Tests

```bash
pip install -r requirements.txt
pytest -q
```

22 tests. The Lead Engine, Messages and launchd are all faked, so they run on any machine, including CI on Linux. They cover message formatting, phone number handling, script-injection safety, the schedule file, and the command line.

## Layout

```
morning_brief/
  brief.py      load today's list from the Lead Engine, format the text
  imessage.py   send via Messages / AppleScript
  schedule.py   install / remove the daily launchd job
  __main__.py   command line
```
