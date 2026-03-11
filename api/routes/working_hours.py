from fastapi import APIRouter, Query, HTTPException
from datetime import datetime
from typing import Optional
import zoneinfo
from api.calculators.working_hours import working_hours_between, add_working_hours, calculate_deadline
from api.calculators.holidays import SUPPORTED_COUNTRIES

router = APIRouter()


def _validate_timezone(tz_name: str) -> None:
    try:
        zoneinfo.ZoneInfo(tz_name)
    except (zoneinfo.ZoneInfoNotFoundError, KeyError):
        raise HTTPException(status_code=400, detail=f"Invalid timezone: '{tz_name}'. Use IANA format e.g. America/New_York.")


def _validate_country(country: Optional[str], region: Optional[str]) -> None:
    if country and country not in SUPPORTED_COUNTRIES:
        raise HTTPException(status_code=400, detail=f"Unsupported country: {country}.")
    if country and region and region not in SUPPORTED_COUNTRIES.get(country, {}).get("regions", {}):
        raise HTTPException(status_code=400, detail=f"Unsupported region '{region}' for country '{country}'.")


@router.get("/between")
def between(
    start: datetime = Query(..., description="Start datetime (ISO 8601, e.g. 2024-03-11T09:00:00)"),
    end: datetime = Query(..., description="End datetime (ISO 8601)"),
    timezone: str = Query("UTC", description="IANA timezone string (e.g. America/New_York)"),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_timezone(timezone)
    _validate_country(country, region)
    hours = working_hours_between(start, end, timezone, country, region)
    return {"start": start, "end": end, "working_hours": hours, "timezone": timezone, "country": country, "region": region}


@router.get("/add")
def add(
    start: datetime = Query(...),
    hours: float = Query(..., gt=0, description="Working hours to add"),
    timezone: str = Query("UTC"),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_timezone(timezone)
    _validate_country(country, region)
    result = add_working_hours(start, hours, timezone, country, region)
    return {"start": start, "hours_added": hours, "result_datetime": result, "timezone": timezone, "country": country, "region": region}


@router.get("/deadline")
def deadline(
    start: datetime = Query(..., description="SLA start datetime"),
    sla_hours: float = Query(..., gt=0, description="SLA duration in working hours"),
    timezone: str = Query("UTC"),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_timezone(timezone)
    _validate_country(country, region)
    result = calculate_deadline(start, sla_hours, timezone, country, region)
    return {
        "start": start,
        "sla_hours": sla_hours,
        "deadline": result["deadline"],
        "business_days_elapsed": result["business_days_elapsed"],
        "calendar_days_elapsed": result["calendar_days_elapsed"],
        "timezone": timezone,
        "country": country,
        "region": region,
    }
