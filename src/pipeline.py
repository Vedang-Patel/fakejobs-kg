import asyncio, json
from sqlalchemy import text
from .db import create_tables, upsert_job, engine
from .ingest_adzuna import fetch_adzuna, normalize_adzuna
from .features import extract
from .score import rules_score
from .push_to_graph import push_post, run_louvain

async def pipeline():
    print("1) Creating tables...")
    create_tables()

    print("2) Fetching jobs from Adzuna...")
    raw = await fetch_adzuna(countries=["ca","us"], what="data entry", pages=4)    
    print(f"   Got {len(raw)} jobs.")

    rows = []
    for r in raw:
        nr = normalize_adzuna(r)
        feats = extract(nr.get("description"))
        risk = rules_score(feats)
        nr["features"] = json.dumps(feats)
        nr["risk_score"] = risk
        rows.append((nr,feats))

    print("3) Saving to Postgres...")
    ids = [upsert_job(row) for row,_ in rows]
    print(f"   Upserted {len(ids)} rows.")

    print("4) Pushing risky jobs (>=3) to Neo4j...")
    pushed = 0
    for row, feats in rows:
        if row["risk_score"] > 0:
            push_post(row, feats)
            pushed += 1
    print(f"   Pushed {pushed} risky jobs.")
    """
    
    print("4) Pushing jobs to Neo4j (temp: push all for testing)...")
    pushed = 0
    for row, feats in rows:
        push_post(row, feats)   # no threshold for this test
        pushed += 1
    print(f"   Pushed {pushed} jobs.")"""


    print("5) Running Louvain...")
    run_louvain()
    print("   Done! Open http://localhost:7474 to explore.")

if __name__ == "__main__":
    asyncio.run(pipeline())
