from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Any
from datetime import date, datetime
from api.calculators.business_days import (
    is_business_day, business_days_between, add_business_days,
    subtract_business_days, next_business_day, previous_business_day,
)
from api.calculators.working_hours import working_hours_between, add_working_hours, calculate_deadline
from api.calculators.holidays import get_holidays, list_holidays, next_holiday, supported_countries
from api.calculators.calendar import week_number, quarter_info, fiscal_year_info, month_boundaries, nth_weekday, days_until, date_info

router = APIRouter()


class BulkRequest(BaseModel):
    endpoint: str
    params: dict[str, Any]


class BulkPayload(BaseModel):
    requests: list[BulkRequest] = Field(..., min_length=1, max_length=50)


def _parse_date(val: Any) -> date:
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    return date.fromisoformat(str(val))


def _dispatch(endpoint: str, params: dict) -> Any:
    """Route a single bulk request to the appropriate calculator function."""
    try:
        if endpoint == "business-days/between":
            count = business_days_between(
                _parse_date(params["start"]), _parse_date(params["end"]),
                params.get("country"), params.get("region")
            )
            return {"business_days": count, "country": params.get("country"), "region": params.get("region")}
        elif endpoint == "business-days/add":
            result = add_business_days(_parse_date(params["date"]), int(params["days"]), params.get("country"), params.get("region"))
            return {"start_date": params["date"], "days_added": int(params["days"]), "result_date": result, "country": params.get("country"), "region": params.get("region")}
        elif endpoint == "business-days/subtract":
            result = subtract_business_days(_parse_date(params["date"]), int(params["days"]), params.get("country"), params.get("region"))
            return {"start_date": params["date"], "days_subtracted": int(params["days"]), "result_date": result, "country": params.get("country"), "region": params.get("region")}
        elif endpoint == "business-days/next":
            result = next_business_day(_parse_date(params["date"]), params.get("country"), params.get("region"))
            return {"from_date": params["date"], "next_business_day": result, "country": params.get("country"), "region": params.get("region")}
        elif endpoint == "business-days/previous":
            result = previous_business_day(_parse_date(params["date"]), params.get("country"), params.get("region"))
            return {"from_date": params["date"], "previous_business_day": result, "country": params.get("country"), "region": params.get("region")}
        elif endpoint == "business-days/is-business-day":
            result = is_business_day(_parse_date(params["date"]), params.get("country"), params.get("region"))
            return {"date": params["date"], "is_business_day": result, "country": params.get("country"), "region": params.get("region")}
        elif endpoint == "calendar/week-number":
            return week_number(_parse_date(params["date"]))
        elif endpoint == "calendar/quarter":
            return quarter_info(_parse_date(params["date"]))
        elif endpoint == "calendar/fiscal-year":
            return fiscal_year_info(_parse_date(params["date"]), int(params.get("fiscal_start_month", 1)))
        elif endpoint == "calendar/days-until":
            return days_until(_parse_date(params["date"]))
        elif endpoint == "calendar/date-info":
            return date_info(_parse_date(params["date"]), params.get("country"), params.get("region"), int(params.get("fiscal_start_month", 1)))
        elif endpoint == "holidays/is-holiday":
            h = get_holidays(_parse_date(params["date"]).year, params["country"], params.get("region"))
            d = _parse_date(params["date"])
            return {"is_holiday": d in h, "holiday_name": h.get(d)}
        elif endpoint == "holidays/list":
            return list_holidays(int(params["year"]), params["country"], params.get("region"))
        elif endpoint == "holidays/next":
            return next_holiday(_parse_date(params["date"]), params["country"], params.get("region"))
        elif endpoint == "holidays/countries":
            return supported_countries()
        elif endpoint == "working-hours/between":
            # params["start"] and params["end"] are datetime strings (e.g. "2024-03-11T09:00:00");
            # timezone-aware dispatch uses timezone_name, not _parse_date.
            start_dt = datetime.fromisoformat(str(params["start"]))
            end_dt = datetime.fromisoformat(str(params["end"]))
            hours = working_hours_between(
                start_dt, end_dt,
                params.get("timezone", "UTC"),
                params.get("country"), params.get("region"),
            )
            return {"working_hours": hours}
        elif endpoint == "working-hours/add":
            # params["start"] is a datetime string; params["hours"] is a float.
            start_dt = datetime.fromisoformat(str(params["start"]))
            result_dt = add_working_hours(
                start_dt, float(params["hours"]),
                params.get("timezone", "UTC"),
                params.get("country"), params.get("region"),
            )
            return {"start": params["start"], "hours_added": float(params["hours"]), "result": result_dt}
        elif endpoint == "working-hours/deadline":
            # params["start"] is a datetime string; params["sla_hours"] is a float.
            start_dt = datetime.fromisoformat(str(params["start"]))
            return calculate_deadline(
                start_dt, float(params["sla_hours"]),
                params.get("timezone", "UTC"),
                params.get("country"), params.get("region"),
            )
        elif endpoint == "calendar/month-boundaries":
            return month_boundaries(
                int(params["year"]), int(params["month"]),
                params.get("country"), params.get("region"),
            )
        elif endpoint == "calendar/nth-weekday":
            result = nth_weekday(
                int(params["year"]), int(params["month"]),
                int(params["n"]), int(params["weekday"]),
            )
            return {"date": result}
        else:
            return {"error": f"Unknown endpoint: {endpoint}"}
    except (KeyError, ValueError) as e:
        return {"error": str(e)}


def _serialize(value: Any) -> Any:
    """Make calculator results JSON-serializable."""
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _serialize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_serialize(i) for i in value]
    return value


@router.post("/bulk")
def bulk(payload: BulkPayload):
    results = []
    for req in payload.requests:
        result = _dispatch(req.endpoint, req.params)
        results.append(_serialize(result))
    return {"count": len(results), "results": results}
