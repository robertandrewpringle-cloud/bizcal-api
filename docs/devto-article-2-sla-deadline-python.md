# Building an SLA Deadline Tracker in Python

"Respond within 24 business hours." Every support team has this commitment. It sounds like a simple timer. In practice, it's one of the most reliably buggy pieces of logic in a ticketing system.

Let's look at what "24 business hours" actually means, why naive implementations fail, and how to build a CLI tool that gets it right.

---

## What "24 Business Hours" Actually Means

If a ticket arrives at 3pm on a Friday, "24 business hours" does not mean Saturday at 3pm. It means:

- Friday 3pm–5pm = 2 hours
- Monday 9am–5pm = 8 hours (2 + 8 = 10)
- Tuesday 9am–5pm = 8 hours (10 + 8 = 18)
- Wednesday 9am–3pm = 6 hours (18 + 6 = 24)
- **Deadline: Wednesday 3pm**

That's a full 5 calendar days after the ticket opened. Any system that just adds `timedelta(hours=24)` to the open time will set the deadline wrong.

Now add DST. The US switches from EST (UTC-5) to EDT (UTC-4) in March. A ticket opened at 9am on the Sunday before the switch, carrying an SLA through Monday, will have an off-by-one-hour error if your code doesn't handle the transition properly.

And add public holidays. If your customer SLA explicitly excludes holidays, a ticket opened Wednesday before Thanksgiving needs to count Thursday and Friday differently.

---

## The Naive Approach

Here's what most teams start with:

```python
from datetime import datetime, timedelta

def sla_deadline(opened_at: datetime, sla_hours: int) -> datetime:
    return opened_at + timedelta(hours=sla_hours)

# Ticket opened Friday 3pm
opened = datetime(2024, 3, 15, 15, 0)
print(sla_deadline(opened, 24))
# → 2024-03-16 15:00:00  (Saturday 3pm — wrong)
```

Some teams add a weekend check:

```python
def sla_deadline_v2(opened_at: datetime, sla_hours: int) -> datetime:
    current = opened_at
    remaining = sla_hours
    while remaining > 0:
        current += timedelta(hours=1)
        if current.weekday() < 5:  # Monday=0, Friday=4
            remaining -= 1
    return current
```

This is better but still wrong:
- It counts all hours on weekdays, not just business hours (9am–5pm)
- It ignores holidays
- It doesn't account for DST — `datetime` objects without timezone info are naive, and arithmetic across DST boundaries is silently incorrect

---

## The Right Tool: BizCal API's `/working-hours/deadline`

[BizCal API](https://rapidapi.com/robertandrewpringle-cloud/api/bizcal-api) has a dedicated endpoint for this: `GET /working-hours/deadline`.

You pass it:
- `start` — the datetime when the SLA clock started (ISO 8601)
- `sla_hours` — the number of working hours in the SLA
- `timezone` — IANA timezone string (e.g. `America/New_York`)
- `country` — for holiday exclusion

It returns the exact deadline datetime, DST-safe, holiday-aware.

```python
import requests

r = requests.get(
    "https://bizcalapi.com/working-hours/deadline",
    params={
        "start": "2024-03-15T15:00:00",
        "sla_hours": 24,
        "timezone": "America/New_York",
        "country": "US",
    },
    headers={
        "X-RapidAPI-Key": "YOUR_API_KEY",
        "X-RapidAPI-Host": "bizcalapi.com",
    },
)
print(r.json()["deadline"])
# → "2024-03-20T15:00:00-04:00"  (Wednesday 3pm, correctly in EDT after DST)
```

Notice the response comes back in the correct offset (`-04:00` for EDT, not `-05:00` for EST) — the API handled the DST transition that occurred on March 10.

---

## Building the CLI Tool

Here's a complete command-line SLA deadline calculator using `requests` and `argparse`:

```python
#!/usr/bin/env python3
"""
sla.py — Calculate SLA deadlines accounting for business hours, holidays, and DST.

Usage:
    python sla.py --start "2024-03-15T15:00:00" --hours 24 --tz "America/New_York" --country US
    python sla.py --start "2024-03-15T15:00:00" --hours 8 --tz "Europe/London" --country GB
"""

import argparse
import sys
import requests


API_KEY = "YOUR_API_KEY"
BASE_URL = "https://bizcalapi.com"
HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "bizcalapi.com",
}


def calculate_deadline(start: str, sla_hours: int, timezone: str, country: str) -> dict:
    """Call BizCal API and return the full response dict."""
    r = requests.get(
        f"{BASE_URL}/working-hours/deadline",
        params={
            "start": start,
            "sla_hours": sla_hours,
            "timezone": timezone,
            "country": country,
        },
        headers=HEADERS,
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


def format_output(result: dict) -> str:
    lines = [
        f"SLA Start:    {result['start']}",
        f"SLA Hours:    {result['sla_hours']}",
        f"Deadline:     {result['deadline']}",
        f"Timezone:     {result['timezone']}",
        f"Country:      {result['country']}",
    ]
    if result.get("holidays_excluded"):
        lines.append(f"Holidays excluded: {', '.join(result['holidays_excluded'])}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Calculate SLA deadlines in business hours.")
    parser.add_argument("--start", required=True, help="SLA start datetime (ISO 8601, e.g. 2024-03-15T15:00:00)")
    parser.add_argument("--hours", type=int, required=True, help="SLA in working hours")
    parser.add_argument("--tz", default="UTC", help="IANA timezone (e.g. America/New_York)")
    parser.add_argument("--country", default="US", help="ISO 3166-1 alpha-2 country code")
    args = parser.parse_args()

    try:
        result = calculate_deadline(args.start, args.hours, args.tz, args.country)
        print(format_output(result))
    except requests.HTTPError as e:
        print(f"API error: {e.response.status_code} — {e.response.text}", file=sys.stderr)
        sys.exit(1)
    except requests.RequestException as e:
        print(f"Request failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
```

Run it:

```bash
# US ticket, 24-hour SLA, opened Friday afternoon
python sla.py --start "2024-03-15T15:00:00" --hours 24 --tz "America/New_York" --country US

# SLA Start:    2024-03-15T15:00:00
# SLA Hours:    24
# Deadline:     2024-03-20T15:00:00-04:00
# Timezone:     America/New_York
# Country:      US

# UK ticket, 8-hour SLA
python sla.py --start "2024-12-24T10:00:00" --hours 8 --tz "Europe/London" --country GB

# SLA Start:    2024-12-24T10:00:00
# SLA Hours:    8
# Deadline:     2024-12-27T10:00:00+00:00
# Timezone:     Europe/London
# Country:      GB
# Holidays excluded: Christmas Day, Boxing Day
```

---

## The DST Case That Catches Everyone

Here's the specific scenario that breaks naive implementations. The US enters DST on the second Sunday of March. In 2024, that's March 10.

```python
# Ticket opened Thursday March 7 at 4pm EST
# 8-hour SLA should resolve to Friday March 8 at 4pm EST — straightforward

# Ticket opened Friday March 8 at 4pm EST
# 8-hour SLA carries over the weekend + through DST switch
# Naive: Monday March 11 at 4pm EST (timedelta(hours=8) over business hours)
# Correct: Monday March 11 at 4pm EDT (UTC-4, not UTC-5)
# The offset in the response changes from -05:00 to -04:00
```

The API uses Python's `zoneinfo` module under the hood, which resolves IANA timezone rules correctly across DST transitions. The `America/New_York` timezone knows about DST; `EST` (a fixed-offset string) does not. Always pass full IANA strings.

---

## Integrating Into a Ticket System

If you're building this into a support platform, the pattern is:

```python
def set_sla_deadline(ticket: dict, sla_hours: int, country: str, timezone: str) -> str:
    """Given a ticket dict with 'created_at', return the SLA deadline ISO string."""
    result = calculate_deadline(
        start=ticket["created_at"],
        sla_hours=sla_hours,
        timezone=timezone,
        country=country,
    )
    return result["deadline"]
```

Store the deadline string in your ticket record. On each status check, compare `datetime.now(tz)` against the parsed deadline. No custom calendar logic in your codebase.

---

## Get Started

Subscribe on RapidAPI: [BizCal API](https://rapidapi.com/robertandrewpringle-cloud/api/bizcal-api)

Free tier: 50 requests/day on US, UK, and AU calendars. Basic is $9.99/mo for 1,000 requests/day across all 15 countries.

The `/working-hours/` group also includes `/between` (count working hours between two datetimes) and `/add` (add N working hours, getting back the resulting datetime) — useful for reporting and scheduling features beyond SLA tracking.
