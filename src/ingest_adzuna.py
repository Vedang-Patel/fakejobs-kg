import os, asyncio, httpx
from .config import ADZUNA_APP_ID, ADZUNA_APP_KEY

API = "https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"

async def fetch_page(client, country: str, page: int, what: str):
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "what": what,
        "results_per_page": 20,
        "content-type": "application/json"
    }
    r = await client.get(API.format(country=country, page=page), params=params)
    r.raise_for_status()
    return r.json().get("results", [])

async def fetch_adzuna(countries=["ca","us"], what="developer", pages=1):
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        raise RuntimeError("Missing Adzuna keys in .env")
    out=[]
    async with httpx.AsyncClient(timeout=30) as client:
        for c in countries:
            for p in range(1, pages+1):
                out += await fetch_page(client, c, p, what)
    return out

def normalize_adzuna(r):
    loc = (r.get("location") or {}).get("display_name")
    area = (r.get("location") or {}).get("area") or []
    country = area[0] if area else None
    return dict(
        source="adzuna",
        external_id=str(r.get("id")),
        title=r.get("title"),
        company=(r.get("company") or {}).get("display_name"),
        description=r.get("description"),
        location=loc,
        country=country,
        salary_min=r.get("salary_min"),
        salary_max=r.get("salary_max"),
        currency=None,
        post_url=r.get("redirect_url")
    )
