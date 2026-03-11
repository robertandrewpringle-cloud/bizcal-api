import copy
from datetime import date
from typing import Optional
import holidays as holidays_lib

# Supported country registry with metadata and sub-national regions
SUPPORTED_COUNTRIES = {
    "US": {
        "name": "United States",
        "code": "US",
        "regions": {
            "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
            "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DC": "District of Columbia",
            "DE": "Delaware", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii",
            "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
            "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine",
            "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
            "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska",
            "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
            "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio",
            "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island",
            "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas",
            "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
            "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
        },
    },
    "GB": {
        "name": "United Kingdom",
        "code": "GB",
        "regions": {
            "ENG": "England", "NIR": "Northern Ireland", "SCT": "Scotland", "WLS": "Wales",
        },
    },
    "CA": {
        "name": "Canada",
        "code": "CA",
        "regions": {
            "AB": "Alberta", "BC": "British Columbia", "MB": "Manitoba",
            "NB": "New Brunswick", "NL": "Newfoundland and Labrador",
            "NS": "Nova Scotia", "NT": "Northwest Territories", "NU": "Nunavut",
            "ON": "Ontario", "PE": "Prince Edward Island", "QC": "Quebec",
            "SK": "Saskatchewan", "YT": "Yukon",
        },
    },
    "AU": {
        "name": "Australia",
        "code": "AU",
        "regions": {
            "ACT": "Australian Capital Territory", "NSW": "New South Wales",
            "NT": "Northern Territory", "QLD": "Queensland",
            "SA": "South Australia", "TAS": "Tasmania",
            "VIC": "Victoria", "WA": "Western Australia",
        },
    },
    "DE": {
        "name": "Germany",
        "code": "DE",
        "regions": {
            "BB": "Brandenburg", "BE": "Berlin", "BW": "Baden-Württemberg",
            "BY": "Bavaria", "HB": "Bremen", "HE": "Hesse", "HH": "Hamburg",
            "MV": "Mecklenburg-Vorpommern", "NI": "Lower Saxony",
            "NW": "North Rhine-Westphalia", "RP": "Rhineland-Palatinate",
            "SH": "Schleswig-Holstein", "SL": "Saarland", "SN": "Saxony",
            "ST": "Saxony-Anhalt", "TH": "Thuringia",
        },
    },
    "FR": {"name": "France", "code": "FR", "regions": {}},
    "ES": {
        "name": "Spain",
        "code": "ES",
        "regions": {
            "AN": "Andalusia", "AR": "Aragon", "AS": "Asturias",
            "CB": "Cantabria", "CE": "Ceuta", "CL": "Castile and León",
            "CM": "Castile-La Mancha", "CN": "Canary Islands",
            "CT": "Catalonia", "EX": "Extremadura", "GA": "Galicia",
            "IB": "Balearic Islands", "LO": "La Rioja", "MA": "Madrid",
            "MC": "Region of Murcia", "ML": "Melilla",
            "NA": "Navarre", "PV": "Basque Country",
            "VC": "Valencian Community",
        },
    },
    "IT": {"name": "Italy", "code": "IT", "regions": {}},
    "NL": {"name": "Netherlands", "code": "NL", "regions": {}},
    "BR": {
        "name": "Brazil",
        "code": "BR",
        "regions": {
            "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá",
            "BA": "Bahia", "CE": "Ceará", "DF": "Federal District",
            "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
            "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso",
            "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí",
            "PR": "Paraná", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
            "RO": "Rondônia", "RR": "Roraima", "RS": "Rio Grande do Sul",
            "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo", "TO": "Tocantins",
        },
    },
    "IN": {
        "name": "India",
        "code": "IN",
        "regions": {
            "AN": "Andaman and Nicobar Islands", "AP": "Andhra Pradesh",
            "AR": "Arunachal Pradesh", "AS": "Assam", "BR": "Bihar",
            "CG": "Chhattisgarh", "CH": "Chandigarh", "DD": "Daman and Diu",
            "DL": "Delhi", "DN": "Dadra and Nagar Haveli", "GA": "Goa",
            "GJ": "Gujarat", "HP": "Himachal Pradesh", "HR": "Haryana",
            "JH": "Jharkhand", "JK": "Jammu and Kashmir", "KA": "Karnataka",
            "KL": "Kerala", "LA": "Ladakh", "LD": "Lakshadweep",
            "MH": "Maharashtra", "ML": "Meghalaya", "MN": "Manipur",
            "MP": "Madhya Pradesh", "MZ": "Mizoram", "NL": "Nagaland",
            "OR": "Odisha", "PB": "Punjab", "PY": "Puducherry",
            "RJ": "Rajasthan", "SK": "Sikkim", "TN": "Tamil Nadu",
            "TR": "Tripura", "TS": "Telangana", "UK": "Uttarakhand",
            "UP": "Uttar Pradesh", "WB": "West Bengal",
        },
    },
    "JP": {"name": "Japan", "code": "JP", "regions": {}},
    "SG": {"name": "Singapore", "code": "SG", "regions": {}},
    "ZA": {"name": "South Africa", "code": "ZA", "regions": {}},
    "NZ": {
        "name": "New Zealand",
        "code": "NZ",
        "regions": {
            "AUK": "Auckland", "BOP": "Bay of Plenty", "CAN": "Canterbury",
            "CIT": "Chatham Islands Territory", "GIS": "Gisborne",
            "HKB": "Hawke's Bay", "MBH": "Marlborough", "MWT": "Manawatu-Whanganui",
            "NSN": "Nelson", "NTL": "Northland", "OTA": "Otago",
            "STL": "Southland", "TAS": "Tasman", "TKI": "Taranaki",
            "WGN": "Wellington", "WKO": "Waikato", "WTC": "West Coast",
        },
    },
}


def get_holidays(year: int, country: str, region: Optional[str] = None) -> dict:
    """Return a dict of {date: holiday_name} for the given country/region/year."""
    if country not in SUPPORTED_COUNTRIES:
        return {}
    try:
        if region and region in SUPPORTED_COUNTRIES[country]["regions"]:
            return dict(holidays_lib.country_holidays(country, subdiv=region, years=year))
        return dict(holidays_lib.country_holidays(country, years=year))
    except (KeyError, NotImplementedError):
        return {}


def is_holiday(d: date, country: str, region: Optional[str] = None) -> bool:
    """Return True if the date is a public holiday (not counting weekends)."""
    h = get_holidays(d.year, country, region)
    return d in h


def list_holidays(year: int, country: str, region: Optional[str] = None) -> list[dict]:
    """Return sorted list of {date, name} dicts for all holidays in a year."""
    h = get_holidays(year, country, region)
    result = [{"date": d, "name": name} for d, name in h.items()]
    return sorted(result, key=lambda x: x["date"])


def next_holiday(from_date: date, country: str, region: Optional[str] = None) -> Optional[dict]:
    """Return the next holiday after from_date (exclusive)."""
    # Search up to 3 years ahead (current year + 2)
    for year_offset in range(3):
        year = from_date.year + year_offset
        h = get_holidays(year, country, region)
        for d in sorted(h.keys()):
            if d > from_date:
                return {"date": d, "name": h[d]}
    return None


def supported_countries() -> dict:
    """Return the full registry of supported countries and their regions."""
    return copy.deepcopy(SUPPORTED_COUNTRIES)
