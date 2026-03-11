from fastapi import APIRouter, Query, HTTPException
from datetime import date
from typing import Optional
from api.calculators.calendar import (
    week_number, quarter_info, fiscal_year_info,
    month_boundaries, nth_weekday, days_until, date_info,
)
from api.calculators.holidays import SUPPORTED_COUNTRIES

router = APIRouter()


def _validate_country(country: Optional[str], region: Optional[str] = None) -> None:
    if country and country not in SUPPORTED_COUNTRIES:
        raise HTTPException(status_code=400, detail=f"Unsupported country: '{country}'.")
    if country and region and region not in SUPPORTED_COUNTRIES[country].get("regions", {}):
        raise HTTPException(status_code=400, detail=f"Unsupported region '{region}' for '{country}'.")


@router.get("/week-number")
def week_number_endpoint(date: date = Query(...)):
    result = week_number(date)
    return {
        "date": date,
        "iso_week": result["iso_week"],
        "iso_year": result["iso_year"],
        "week_start": result["week_start"],
        "week_end": result["week_end"],
    }


@router.get("/quarter")
def quarter_endpoint(date: date = Query(...)):
    result = quarter_info(date)
    return {"date": date, **result}


@router.get("/fiscal-year")
def fiscal_year_endpoint(
    date: date = Query(...),
    fiscal_start_month: int = Query(1, ge=1, le=12, description="Month fiscal year starts (1=Jan, 4=Apr, 10=Oct)"),
):
    result = fiscal_year_info(date, fiscal_start_month)
    return {"date": date, **result}


@router.get("/month-boundaries")
def month_boundaries_endpoint(
    year: int = Query(..., ge=1900, le=2100),
    month: int = Query(..., ge=1, le=12),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = month_boundaries(year, month, country, region)
    return result


@router.get("/nth-weekday")
def nth_weekday_endpoint(
    year: int = Query(..., ge=1900, le=2100),
    month: int = Query(..., ge=1, le=12),
    n: int = Query(..., description="Nth occurrence (1-5) or -1 for last"),
    weekday: int = Query(..., ge=0, le=6, description="Weekday: 0=Monday, 6=Sunday"),
):
    try:
        result = nth_weekday(year, month, n, weekday)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    weekday_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return {
        "year": year, "month": month, "n": n,
        "weekday": weekday, "weekday_name": weekday_names[weekday],
        "date": result,
    }


@router.get("/days-until")
def days_until_endpoint(date: date = Query(...)):
    result = days_until(date)
    return {"date": date, **result}


@router.get("/date-info")
def date_info_endpoint(
    date: date = Query(...),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    fiscal_start_month: int = Query(1, ge=1, le=12),
):
    _validate_country(country, region)
    return date_info(date, country, region, fiscal_start_month)
