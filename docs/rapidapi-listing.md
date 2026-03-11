# BizCal API — RapidAPI Listing Copy

## Short Description (under 100 chars)
Business days, working hours & holiday calendars for 15 countries. 22 endpoints.

## Long Description

**Stop building date logic from scratch.** BizCal API gives you production-ready business calendar endpoints so you can ship features faster.

Handling business day calculations, SLA deadlines, holiday-aware scheduling, fiscal years, and working hours across 15 countries is hard. Timezone math, regional holiday variations, DST transitions — BizCal handles it all.

### What's included

**Business Days (6 endpoints)**
- Count business days between two dates (holiday-aware)
- Add or subtract N business days
- Next/previous business day
- Check if a date is a business day

**Working Hours (3 endpoints)**
- Count working hours between two datetimes (timezone-aware, DST-safe)
- Add N working hours to a datetime
- SLA deadline calculator — given start + N hours, return expiry datetime

**Holidays (4 endpoints)**
- List all holidays for a country/region/year
- Check if a date is a public holiday
- Next upcoming holiday from a given date
- Supported countries list (200+ region calendars)

**Calendar Intelligence (8 endpoints)**
- ISO week number
- Quarter info (start/end dates, days remaining)
- Fiscal year info (configurable start month)
- First/last business day of a month
- Nth weekday of a month (e.g. 3rd Monday of March)
- Days until end of week/month/quarter/year
- Date info mega-endpoint — all calendar facts in one call

**Bulk (Pro — 1 endpoint)**
- Batch up to 50 date calculations in a single POST request

### Country coverage

15 countries with sub-national regions (~200 distinct calendars):
🇺🇸 United States (all 50 states + DC) · 🇬🇧 United Kingdom (England, Scotland, Wales, Northern Ireland) · 🇨🇦 Canada (all 13 provinces) · 🇦🇺 Australia (all 8 states) · 🇩🇪 Germany (all 16 Länder) · 🇫🇷 France · 🇪🇸 Spain · 🇮🇹 Italy · 🇳🇱 Netherlands · 🇧🇷 Brazil (26 states) · 🇮🇳 India (28 states) · 🇯🇵 Japan · 🇸🇬 Singapore · 🇿🇦 South Africa · 🇳🇿 New Zealand

### Use cases

- Project management tools (due date calculators)
- HR and payroll systems (working day calculations)
- SLA and support ticket systems (deadline tracking)
- E-commerce shipping estimates (business day delivery)
- Scheduling and booking platforms (holiday-aware)
- Global compliance tools (multi-country holiday calendars)

### Pricing tiers

| Tier | Price | Requests/day | Countries |
|------|-------|--------------|-----------|
| Free | $0 | 50 | US, UK, AU only |
| Basic | $9.99/mo | 1,000 | All 15 countries |
| Pro | $29.99/mo | 10,000 | All + /bulk endpoint |
| Ultra | $99.99/mo | Unlimited | All + priority support |

### Design

- Pure computation — no external API calls, no database
- All results in JSON
- All standard endpoints use query parameters (GET)
- Sub-50ms response times
- DST-safe working hours via IANA timezone strings

## Code Examples

### curl — count business days between two dates
```bash
curl "https://bizcalapi.com/business-days/between?start=2024-03-11&end=2024-03-22&country=US&region=NY" \
  -H "X-RapidAPI-Key: YOUR_API_KEY" \
  -H "X-RapidAPI-Host: bizcalapi.com"
```

### Python — SLA deadline calculator
```python
import requests

url = "https://bizcalapi.com/working-hours/deadline"
params = {
    "start": "2024-03-11T09:00:00",
    "sla_hours": 24,
    "timezone": "America/New_York",
    "country": "US",
}
headers = {
    "X-RapidAPI-Key": "YOUR_API_KEY",
    "X-RapidAPI-Host": "bizcalapi.com",
}
r = requests.get(url, params=params, headers=headers)
print(r.json()["deadline"])
```

### JavaScript — check if today is a holiday
```javascript
const response = await fetch(
  'https://bizcalapi.com/holidays/is-holiday?date=2024-12-25&country=US',
  {
    headers: {
      'X-RapidAPI-Key': 'YOUR_API_KEY',
      'X-RapidAPI-Host': 'bizcalapi.com',
    },
  }
);
const data = await response.json();
console.log(data.is_holiday); // true
```

## Tags
business-days, calendar, holidays, working-hours, SLA, date-math, scheduling, timezone, fiscal-year, business-calendar
