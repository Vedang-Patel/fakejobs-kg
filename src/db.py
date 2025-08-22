from sqlalchemy import create_engine, text
from .config import POSTGRES_DSN

engine = create_engine(POSTGRES_DSN, future=True)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS jobs_norm (
  id BIGSERIAL PRIMARY KEY,
  source TEXT NOT NULL,
  external_id TEXT NOT NULL,
  title TEXT,
  company TEXT,
  description TEXT,
  location TEXT,
  country TEXT,
  salary_min NUMERIC,
  salary_max NUMERIC,
  currency TEXT,
  post_url TEXT,
  features JSONB DEFAULT '{}'::jsonb,
  risk_score NUMERIC DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_source_ext ON jobs_norm(source, external_id);
"""

def create_tables():
    with engine.begin() as con:
        con.execute(text(SCHEMA_SQL))

def upsert_job(row: dict):
    sql = text("""
        INSERT INTO jobs_norm(source, external_id, title, company, description, location, country,
                              salary_min, salary_max, currency, post_url, features, risk_score)
        VALUES (:source, :external_id, :title, :company, :description, :location, :country,
                :salary_min, :salary_max, :currency, :post_url, :features, :risk_score)
        ON CONFLICT (source, external_id) DO UPDATE
        SET title=EXCLUDED.title,
            company=EXCLUDED.company,
            description=EXCLUDED.description,
            risk_score=EXCLUDED.risk_score,
            features=EXCLUDED.features
        RETURNING id;
    """)
    with engine.begin() as con:
        res = con.execute(sql, row)
        return res.scalar_one()

def fetch_jobs(limit=100):
    with engine.begin() as con:
        res = con.execute(text("SELECT * FROM jobs_norm ORDER BY id DESC LIMIT :l"), {"l": limit})
        return [dict(r) for r in res.fetchall()]
