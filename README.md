# BizCal API

![RapidAPI Subscribers](https://img.shields.io/badge/RapidAPI-Subscribe-blue)

Business days, working hours, and holiday calendars for 15 countries — one API. 22 endpoints covering business day math, SLA deadline tracking, fiscal year calculations, and calendar intelligence.

## Quick Start

```bash
curl "https://bizcalapi.com/business-days/between?start=2024-03-11&end=2024-03-22&country=US" \
  -H "X-RapidAPI-Key: YOUR_API_KEY"
# → {"business_days": 8, "country": "US", "region": null}
```

## Endpoints

### Business Days
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/business-days/between` | Count business days between two dates |
| GET | `/business-days/add` | Add N business days to a date |
| GET | `/business-days/subtract` | Subtract N business days from a date |
| GET | `/business-days/next` | Next business day |
| GET | `/business-days/previous` | Previous business day |
| GET | `/business-days/is-business-day` | Check if a date is a business day |

### Working Hours
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/working-hours/between` | Working hours between two datetimes |
| GET | `/working-hours/add` | Add N working hours to a datetime |
| GET | `/working-hours/deadline` | SLA deadline calculator |

### Holidays
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/holidays/list` | All holidays for a country/region/year |
| GET | `/holidays/is-holiday` | Check if a date is a public holiday |
| GET | `/holidays/next` | Next upcoming holiday |
| GET | `/holidays/countries` | List supported countries and regions |

### Calendar Intelligence
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/calendar/week-number` | ISO week number for a date |
| GET | `/calendar/quarter` | Quarter info with start/end dates |
| GET | `/calendar/fiscal-year` | Fiscal year info (configurable start month) |
| GET | `/calendar/month-boundaries` | First/last business day of a month |
| GET | `/calendar/nth-weekday` | Nth weekday of a month |
| GET | `/calendar/days-until` | Days until end of week/month/quarter/year |
| GET | `/calendar/date-info` | All calendar facts about a date in one call |

### Bulk (Pro)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/bulk` | Batch up to 50 calculations per request |

## Code Examples

### Python
```python
import requests

headers = {
    "X-RapidAPI-Key": "YOUR_API_KEY",
    "X-RapidAPI-Host": "bizcalapi.com",
}

# Add 10 business days, skipping US holidays
r = requests.get(
    "https://bizcalapi.com/business-days/add",
    params={"date": "2024-12-20", "days": 10, "country": "US"},
    headers=headers,
)
print(r.json())
# → {"start_date": "2024-12-20", "days_added": 10, "result_date": "2025-01-07", ...}

# SLA deadline — 24 working hours from 9am EST
r = requests.get(
    "https://bizcalapi.com/working-hours/deadline",
    params={"start": "2024-03-11T09:00:00", "sla_hours": 24, "timezone": "America/New_York", "country": "US"},
    headers=headers,
)
print(r.json()["deadline"])
```

### JavaScript
```javascript
const API_KEY = 'YOUR_API_KEY';
const BASE = 'https://bizcalapi.com';
const headers = { 'X-RapidAPI-Key': API_KEY, 'X-RapidAPI-Host': 'bizcalapi.com' };

// Get all German Bavaria holidays for 2024
const r = await fetch(`${BASE}/holidays/list?country=DE&region=BY&year=2024`, { headers });
const { holidays } = await r.json();
console.log(holidays.length); // 14+

// All calendar facts about a date
const info = await fetch(`${BASE}/calendar/date-info?date=2024-12-25&country=GB`, { headers });
console.log(await info.json());
```

## Country Coverage

| Country | Regions |
|---------|---------|
| 🇺🇸 United States | All 50 states + DC |
| 🇬🇧 United Kingdom | England, Scotland, Wales, Northern Ireland |
| 🇨🇦 Canada | All 13 provinces + territories |
| 🇦🇺 Australia | All 8 states + territories |
| 🇩🇪 Germany | All 16 Länder |
| 🇫🇷 France | Metropolitan + overseas |
| 🇪🇸 Spain | National + 17 communities |
| 🇮🇹 Italy | National + provinces |
| 🇳🇱 Netherlands | National |
| 🇧🇷 Brazil | National + 26 states |
| 🇮🇳 India | National + 28 states |
| 🇯🇵 Japan | National |
| 🇸🇬 Singapore | National |
| 🇿🇦 South Africa | National |
| 🇳🇿 New Zealand | National + regions |

## Pricing

| Tier | Price | Requests/day |
|------|-------|--------------|
| Free | $0 | 50 (US, UK, AU only) |
| Basic | $9.99/mo | 1,000 |
| Pro | $29.99/mo | 10,000 + /bulk endpoint |
| Ultra | $99.99/mo | Unlimited |

**[Subscribe on RapidAPI →](https://rapidapi.com/robertandrewpringle-cloud/api/bizcal-api)**

## Tech

- Python 3.12, FastAPI, Uvicorn
- Holiday data: [`holidays`](https://pypi.org/project/holidays/) library (200+ region calendars)
- Timezone math: Python `zoneinfo` (stdlib, DST-safe)
- Zero external API dependencies — pure computation
