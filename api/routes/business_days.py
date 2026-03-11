from fastapi import APIRouter, Query, HTTPException
from datetime import date
from typing import Optional
from api.calculators.business_days import (
    is_business_day, business_days_between,
    add_business_days, subtract_business_days,
    next_business_day, previous_business_day,
)
from api.calculators.holidays import SUPPORTED_COUNTRIES

router = APIRouter()


def _validate_country(country: Optional[str], region: Optional[str]) -> None:
    if country and country not in SUPPORTED_COUNTRIES:
        raise HTTPException(status_code=400, detail=f"Unsupported country: {country}. See /holidays/countries.")
    if country and region and region not in SUPPORTED_COUNTRIES.get(country, {}).get("regions", {}):
        raise HTTPException(status_code=400, detail=f"Unsupported region '{region}' for country '{country}'.")


@router.get("/between")
def between(
    start: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end: date = Query(..., description="End date (YYYY-MM-DD)"),
    country: Optional[str] = Query(None, description="ISO country code (e.g. US, GB)"),
    region: Optional[str] = Query(None, description="Sub-national region code (e.g. TX, ENG)"),
):
    _validate_country(country, region)
    count = business_days_between(start, end, country, region)
    return {"start": start, "end": end, "business_days": count, "country": country, "region": region}


@router.get("/add")
def add(
    date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    days: int = Query(..., ge=0, description="Number of business days to add"),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = add_business_days(date, days, country, region)
    return {"start_date": date, "days_added": days, "result_date": result, "country": country, "region": region}


@router.get("/subtract")
def subtract(
    date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    days: int = Query(..., ge=0, description="Number of business days to subtract"),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = subtract_business_days(date, days, country, region)
    return {"start_date": date, "days_subtracted": days, "result_date": result, "country": country, "region": region}


@router.get("/next")
def next(
    date: date = Query(...),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = next_business_day(date, country, region)
    return {"from_date": date, "next_business_day": result, "country": country, "region": region}


@router.get("/previous")
def previous(
    date: date = Query(...),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = previous_business_day(date, country, region)
    return {"from_date": date, "previous_business_day": result, "country": country, "region": region}


@router.get("/is-business-day")
def check_is_business_day(
    date: date = Query(...),
    country: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = is_business_day(date, country, region)
    return {"date": date, "is_business_day": result, "country": country, "region": region}
