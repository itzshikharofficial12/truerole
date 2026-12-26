"""Drops listings that are clearly outside India. Owner: Dev 1.

A listing is dropped only when every place on it is recognised as outside India. Blank, "Remote",
"APAC", "Worldwide" and anything unrecognised are kept, because unknown is not "no".
"""

import re
from typing import Any


def _words(names: str, flags: int = re.IGNORECASE) -> re.Pattern[str]:
    return re.compile(rf"(?<!\w)(?:{names})(?!\w)", flags)


# India, or wide enough to include it. Any match keeps the listing.
_KEEP = _words(
    "India|IND|APAC|Asia|Global|Worldwide|Anywhere|International|"
    "Andhra Pradesh|Arunachal Pradesh|Assam|Bihar|Chhattisgarh|Goa|Gujarat|Haryana|"
    "Himachal Pradesh|Jharkhand|Karnataka|Kerala|Madhya Pradesh|Maharashtra|Manipur|Meghalaya|"
    "Mizoram|Nagaland|Odisha|Punjab|Rajasthan|Sikkim|Tamil Nadu|Telangana|Tripura|"
    "Uttar Pradesh|Uttarakhand|West Bengal|Delhi|NCR|Bengaluru|Bangalore|Hyderabad|Gurgaon|"
    "Gurugram|Mumbai|Pune|Chennai|Noida|Kolkata|Ahmedabad|Jaipur|Kochi|Chandigarh|Indore|"
    "Lucknow|Mohali|Coimbatore"
)

# Countries, regions that exclude India, and US states by name. Two-letter state codes are left
# out on purpose: several are also Indian codes (TN, GA, OR).
_FOREIGN_REGIONS = (
    _words(
        "United States|United Kingdom|Great Britain|England|Canada|Mexico|Brazil|Colombia|"
        "Costa Rica|Ireland|France|Germany|Spain|Portugal|Italy|Netherlands|Belgium|Luxembourg|"
        "Switzerland|Sweden|Norway|Denmark|Finland|Poland|Czech Republic|Hungary|Romania|Serbia|"
        "Greece|Croatia|Korea|Europe|North America|Latin America|Americas|AMER|NAMER|"
        "Israel|United Arab Emirates|UAE|Saudi Arabia|Japan|South Korea|China|Taiwan|"
        "Hong Kong|Singapore|Malaysia|Indonesia|Thailand|Philippines|Australia|New Zealand|"
        "Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|"
        "Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|"
        "Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|"
        "New Hampshire|New Jersey|New Mexico|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|"
        "Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|"
        "Virginia|Washington|West Virginia|Wisconsin|Wyoming|District of Columbia|Ontario|Quebec"
    ),
    # Case matters: "us" is also an English word.
    _words(r"US|USA|U\.S\.|UK", flags=0),
)

_FOREIGN_CITIES = _words(
    "San Francisco|SF|San Jose|San Mateo|Santa Clara|Mountain View|Palo Alto|New York|NYC|"
    "Seattle|Bellevue|Austin|Boston|Chicago|Denver|Atlanta|Dallas|Houston|Phoenix|Toronto|"
    "Vancouver|Montreal|London|Dublin|Paris|Berlin|Munich|Amsterdam|Madrid|Barcelona|Lisbon|"
    "Milan|Rome|Stockholm|Aarhus|Zurich|Warsaw|Prague|Belgrade|Bucharest|Tel Aviv|Dubai|Riyadh|"
    "Tokyo|Osaka|Seoul|Beijing|Shanghai|Shenzhen|Taipei|Taoyuan|Sydney|Melbourne|Auckland|"
    "Manila|Jakarta|Sao Paulo|São Paulo|Mexico City|Johannesburg"
)

_SEPARATORS = re.compile(r"[;|•/\n]|\s+or\s+", re.IGNORECASE)
_REMOTE_ITEM = re.compile(r"(?:^|,)\s*remote\s*(?:,|$)", re.IGNORECASE)
# How someone works, not where. Ignored when a real place is also given.
_WORK_STYLE = {"hybrid", "in-office", "onsite", "on-site"}


def _is_foreign(place: str) -> bool:
    if any(pattern.search(place) for pattern in _FOREIGN_REGIONS):
        return True
    # "Chicago, Remote" may mean remote from anywhere; "Remote, Germany" does not.
    return bool(_FOREIGN_CITIES.search(place)) and not _REMOTE_ITEM.search(place)


def _places(source: str, payload: dict[str, Any]) -> list[Any]:
    """Every place a job board gives for one job."""
    if source == "greenhouse":
        # An office's name and address describe one place: "Pittsburgh" alone is not recognised,
        # "Pittsburgh, Pennsylvania, United States" is.
        offices = [
            ", ".join(part for part in (o.get("name"), o.get("location")) if part)
            for o in payload.get("offices") or []
        ]
        return [(payload.get("location") or {}).get("name"), *offices]
    if source == "lever":
        categories = payload.get("categories") or {}
        india = "India" if payload.get("country") == "IN" else None
        return [categories.get("location"), *(categories.get("allLocations") or []), india]
    if source == "ashby":
        others = payload.get("secondaryLocations") or []
        places: list[Any] = []
        for entry in [payload, *others]:
            address = entry.get("address") or {}
            address = address.get("postalAddress", address)
            places += [entry.get("location"), address.get("addressCountry")]
        return places
    return []  # an unknown source is never filtered


def mentions_india(places: list[str]) -> bool:
    """True when a place is in India, or is a region that includes it."""
    return any(_KEEP.search(place) for place in places)


def is_outside_india(source: str, payload: dict[str, Any]) -> bool:
    """True only when the listing is clearly outside India."""
    text = [p for p in _places(source, payload) if isinstance(p, str)]
    if mentions_india(text):
        return False
    segments = [s.strip() for p in text for s in _SEPARATORS.split(p)]
    segments = [s for s in segments if s and s.lower() not in _WORK_STYLE]
    return bool(segments) and all(_is_foreign(s) for s in segments)
