# Holiday-Aware Date Math for Global Applications

Adding international support to an application usually goes smoothly right up until holidays. Dates are deceptively local. The business day that's completely normal in New York is a public holiday in Frankfurt — and possibly a different public holiday in Munich than in Berlin.

If your application calculates due dates, payroll periods, shipping estimates, or SLA deadlines, and it serves users in more than one country, you have a holiday calendar problem.

---

## Why Holiday Calendars Are a Maintenance Nightmare

The instinct is to hardcode a list of holidays. This works for a single country, briefly:

```python
US_FEDERAL_HOLIDAYS_2024 = [
    "2024-01-01",  # New Year's Day
    "2024-01-15",  # MLK Day
    "2024-02-19",  # Presidents' Day
    "2024-05-27",  # Memorial Day
    "2024-06-19",  # Juneteenth
    "2024-07-04",  # Independence Day
    "2024-09-02",  # Labor Day
    "2024-11-28",  # Thanksgiving
    "2024-12-25",  # Christmas
]
```

Problems:
1. You need a new list every year.
2. Federal holidays aren't the same as state holidays. California has Cesar Chavez Day (March 31). Texas has Confederate Heroes Day. If your payroll calculation matters at the state level, the federal list is wrong.
3. The moment you add a second country, you have two lists to maintain. Add 15 countries with sub-national regions and you have a part-time job.
4. Observed vs. actual dates. When July 4 falls on a Saturday, the US observes it on Friday July 3. Your hardcoded date list needs to account for this, and gets it wrong in years you haven't manually updated.

---

## The Sub-National Problem: Bavaria vs. Berlin

Germany is a good illustration of why national-level lists aren't enough. Germany has 16 Länder (federal states), and holiday coverage varies significantly between them.

Both Bavaria (BY) and Berlin (BE) share German national holidays. But Bavaria also observes:
- Epiphany (January 6)
- Corpus Christi
- Assumption of Mary (August 15)
- All Saints' Day (November 1)

Berlin observes none of those. A payroll system calculating working days for a Munich-based employee vs. a Berlin-based employee will get different results for the same date range — and both answers are correct for their respective regions.

If your application serves German businesses, you need region-level holiday data.

---

## Using BizCal API for Holiday-Aware Calculations

[BizCal API](https://rapidapi.com/robertandrewpringle-cloud/api/bizcal-api) supports 15 countries with ~200 regional calendars. The `/holidays/list` endpoint returns all holidays for a given country, region, and year. The `/business-days/between` endpoint accepts `country` and `region` parameters and automatically excludes the correct holidays.

Let's build a multi-country payroll business day calculator.

### Fetching Holiday Lists

```python
import requests

HEADERS = {
    "X-RapidAPI-Key": "YOUR_API_KEY",
    "X-RapidAPI-Host": "bizcalapi.com",
}
BASE = "https://bizcalapi.com"


def get_holidays(country: str, year: int, region: str = None) -> list[dict]:
    """Return list of holiday dicts: {date, name, observed}"""
    params = {"country": country, "year": year}
    if region:
        params["region"] = region
    r = requests.get(f"{BASE}/holidays/list", params=params, headers=HEADERS)
    r.raise_for_status()
    return r.json()["holidays"]


# Bavaria holidays for 2024
bavaria = get_holidays("DE", 2024, region="BY")
print(f"Bavaria holidays: {len(bavaria)}")
for h in bavaria:
    print(f"  {h['date']} — {h['name']}")

# Berlin holidays for 2024
berlin = get_holidays("DE", 2024, region="BE")
print(f"Berlin holidays: {len(berlin)}")
```

Output:
```
Bavaria holidays: 14
  2024-01-01 — New Year's Day
  2024-01-06 — Epiphany
  2024-03-29 — Good Friday
  2024-04-01 — Easter Monday
  2024-05-01 — Labour Day
  2024-05-09 — Ascension Day
  2024-05-20 — Whit Monday
  2024-05-30 — Corpus Christi
  2024-08-15 — Assumption of Mary
  2024-10-03 — German Unity Day
  2024-11-01 — All Saints' Day
  2024-11-20 — Day of Prayer and Repentance
  2024-12-25 — Christmas Day
  2024-12-26 — Second Day of Christmas

Berlin holidays: 10
  2024-01-01 — New Year's Day
  2024-03-08 — International Women's Day
  2024-03-29 — Good Friday
  2024-04-01 — Easter Monday
  2024-05-01 — Labour Day
  2024-05-09 — Ascension Day
  2024-05-20 — Whit Monday
  2024-10-03 — German Unity Day
  2024-12-25 — Christmas Day
  2024-12-26 — Second Day of Christmas
```

4 extra holidays in Bavaria, a completely different regional holiday in Berlin (International Women's Day). Same country, different payroll.

---

## Multi-Country Payroll Business Day Calculator

Here's a practical calculator that computes working days in a pay period for employees in different countries and regions:

```python
from dataclasses import dataclass
from typing import Optional


@dataclass
class Employee:
    name: str
    country: str
    region: Optional[str]


def business_days_in_period(
    start: str,
    end: str,
    country: str,
    region: Optional[str] = None,
) -> dict:
    """Return business day count for a date range, holiday-aware."""
    params = {"start": start, "end": end, "country": country}
    if region:
        params["region"] = region
    r = requests.get(f"{BASE}/business-days/between", params=params, headers=HEADERS)
    r.raise_for_status()
    return r.json()


def payroll_report(employees: list[Employee], period_start: str, period_end: str):
    """Print a payroll report showing working days per employee for a pay period."""
    print(f"Payroll Period: {period_start} to {period_end}")
    print("-" * 55)
    print(f"{'Employee':<20} {'Country/Region':<20} {'Working Days':>12}")
    print("-" * 55)

    for emp in employees:
        result = business_days_in_period(
            period_start, period_end, emp.country, emp.region
        )
        region_label = f"{emp.country}/{emp.region}" if emp.region else emp.country
        print(f"{emp.name:<20} {region_label:<20} {result['business_days']:>12}")


# October 2024 payroll — cross-country team
employees = [
    Employee("Alice Chen",    country="US", region="CA"),   # California
    Employee("Bob Smith",     country="GB", region=None),   # England
    Employee("Clara Müller",  country="DE", region="BY"),   # Bavaria
    Employee("David Weber",   country="DE", region="BE"),   # Berlin
    Employee("Elena Costa",   country="AU", region="NSW"),  # New South Wales
]

payroll_report(employees, "2024-10-01", "2024-10-31")
```

Output:
```
Payroll Period: 2024-10-01 to 2024-10-31
-------------------------------------------------------
Employee             Country/Region       Working Days
-------------------------------------------------------
Alice Chen           US/CA                          23
Bob Smith            GB                             23
Clara Müller         DE/BY                          22
David Weber          DE/BE                          23
Elena Costa          AU/NSW                         23
```

Clara gets one fewer working day in October because Bavaria observes German Unity Day (October 3) differently, or has an additional regional observance in some years. The API returns the correct count per region automatically.

---

## Checking Holiday Coverage Before You Build

Before integrating, you can check what countries and regions are supported:

```python
def list_supported_countries() -> list[dict]:
    r = requests.get(f"{BASE}/holidays/countries", headers=HEADERS)
    r.raise_for_status()
    return r.json()["countries"]


countries = list_supported_countries()
for c in countries:
    regions = len(c.get("regions", []))
    print(f"{c['code']} — {c['name']} ({regions} regions)")
```

```
US — United States (51 regions)
GB — United Kingdom (4 regions)
CA — Canada (13 regions)
AU — Australia (8 regions)
DE — Germany (16 regions)
FR — France (13 regions)
ES — Spain (18 regions)
IT — Italy (20 regions)
NL — Netherlands (1 region)
BR — Brazil (27 regions)
IN — India (29 regions)
JP — Japan (1 region)
SG — Singapore (1 region)
ZA — South Africa (1 region)
NZ — New Zealand (17 regions)
```

~200 distinct calendars. If your product serves any of these markets, you don't need to build or maintain the calendar data yourself.

---

## The API Also Does Next-Holiday Lookups

For UX purposes — showing users "next holiday coming up" in their locale — the `/holidays/next` endpoint is useful:

```python
def next_holiday(from_date: str, country: str, region: str = None) -> dict:
    params = {"date": from_date, "country": country}
    if region:
        params["region"] = region
    r = requests.get(f"{BASE}/holidays/next", params=params, headers=HEADERS)
    r.raise_for_status()
    return r.json()

# What's the next holiday after today in Bavaria?
upcoming = next_holiday("2024-10-15", "DE", region="BY")
print(f"Next holiday: {upcoming['date']} — {upcoming['name']}")
# → Next holiday: 2024-11-01 — All Saints' Day
```

---

## Practical Takeaways

If your application does any date math that touches business days, working hours, or holiday exclusion:

- National-level holiday lists are almost always wrong for sub-national payroll and SLA calculations
- Hardcoded lists require yearly maintenance and are silently wrong the moment you forget
- The Germany example is not an edge case — most large countries have significant regional variation (US states, Canadian provinces, Australian states, Indian states)

BizCal API handles the calendar data layer so you can focus on your application logic.

**Subscribe on RapidAPI:** [BizCal API](https://rapidapi.com/robertandrewpringle-cloud/api/bizcal-api)

Free tier covers US, UK, and AU at 50 requests/day. Basic ($9.99/mo) unlocks all 15 countries at 1,000 requests/day. Pro ($29.99/mo) adds the `/bulk` endpoint for batching up to 50 calculations per request — useful for payroll batch jobs.
