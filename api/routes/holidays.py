from fastapi import APIRouter, Query, HTTPException
from datetime import date
from typing import Optional
from api.calculators.holidays import (
    get_holidays, is_holiday, list_holidays, next_holiday, supported_countries,
    SUPPORTED_COUNTRIES,
)

router = APIRouter()


def _validate_country(country: str, region: Optional[str] = None) -> None:
    if country not in SUPPORTED_COUNTRIES:
        raise HTTPException(status_code=400, detail=f"Unsupported country: '{country}'. See /holidays/countries.")
    if region and region not in SUPPORTED_COUNTRIES[country].get("regions", {}):
        raise HTTPException(status_code=400, detail=f"Unsupported region '{region}' for country '{country}'.")


@router.get("/list")
def list_endpoint(
    country: str = Query(..., description="ISO country code"),
    year: int = Query(..., ge=1900, le=2100, description="Year"),
    region: Optional[str] = Query(None, description="Sub-national region code"),
):
    _validate_country(country, region)
    holidays = list_holidays(year, country, region)
    return {
        "country": country,
        "region": region,
        "year": year,
        "count": len(holidays),
        "holidays": [{"date": h["date"].isoformat(), "name": h["name"]} for h in holidays],
    }


@router.get("/is-holiday")
def is_holiday_endpoint(
    date: date = Query(...),
    country: str = Query(...),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    h = get_holidays(date.year, country, region)
    holiday_name = h.get(date)
    return {
        "date": date,
        "country": country,
        "region": region,
        "is_holiday": holiday_name is not None,
        "holiday_name": holiday_name or None,
    }


@router.get("/next")
def next_endpoint(
    date: date = Query(...),
    country: str = Query(...),
    region: Optional[str] = Query(None),
):
    _validate_country(country, region)
    result = next_holiday(date, country, region)
    if not result:
        raise HTTPException(status_code=404, detail="No upcoming holidays found in the next 3 years.")
    return {
        "from_date": date,
        "country": country,
        "region": region,
        "next_holiday": {"date": result["date"].isoformat(), "name": result["name"]},
    }


@router.get("/countries")
def countries_endpoint():
    sc = supported_countries()
    return {
        "count": len(sc),
        "countries": [
            {
                "code": code,
                "name": info["name"],
                "region_count": len(info["regions"]),
                "regions": info["regions"],
            }
            for code, info in sc.items()
        ],
    }
