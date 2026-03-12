from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from api.routes.business_days import router as business_days_router
from api.routes.working_hours import router as working_hours_router
from api.routes.holidays import router as holidays_router
from api.routes.calendar import router as calendar_router
from api.routes.bulk import router as bulk_router

app = FastAPI(
    title="BizCal API",
    description=(
        "Business calendar API for developers. Business days, working hours, "
        "and holiday calendars for 15 countries with sub-national regions. "
        "22 endpoints covering business day math, SLA deadlines, fiscal years, "
        "and calendar intelligence."
    ),
    version="1.0.0",
    contact={"name": "BizCal API", "url": "https://rapidapi.com"},
)

app.include_router(business_days_router, prefix="/business-days", tags=["Business Days"])
app.include_router(working_hours_router, prefix="/working-hours", tags=["Working Hours"])
app.include_router(holidays_router, prefix="/holidays", tags=["Holidays"])
app.include_router(calendar_router, prefix="/calendar", tags=["Calendar"])
app.include_router(bulk_router, tags=["Bulk"])


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
