from neo4j import GraphDatabase
from .config import NEO4J_URI, NEO4J_USER, NEO4J_PASS

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))

MERGE_CYPHER = """
MERGE (p:Posting {id:$pid})
SET p.title=$title, p.company=$company, p.risk=$risk, p.source=$source, p.url=$url

FOREACH (e IN $emails | MERGE (m:Email {addr:e}) MERGE (p)-[:HAS_EMAIL]->(m))
FOREACH (d IN $domains | MERGE (dom:Domain {host:d}) MERGE (p)-[:USES_DOMAIN]->(dom))
MERGE (emp:Employer {name:$company}) MERGE (p)-[:POSTED_BY]->(emp)
"""

def push_post(row, feats):
    pid = f"{row['source']}:{row['external_id']}"
    with driver.session() as s:
        s.run(MERGE_CYPHER, {
            "pid": pid,
            "title": row.get("title"),
            "company": row.get("company") or "Unknown",
            "risk": float(row.get("risk_score") or 0),
            "source": row.get("source"),
            "url": row.get("post_url"),
            "emails": feats.get("emails", []),
            "domains": feats.get("domains", [])
        })

def run_louvain():
    with driver.session() as s:
        # If there are no Posting nodes, skip to avoid GDS label-not-found error
        count = s.run("MATCH (p:Posting) RETURN count(p) AS c").single()["c"]
        if not count:
            print("No Posting nodes in Neo4j; skipping Louvain (nothing pushed).")
            return

        # Drop old named graph (ignore if missing)
        try:
            s.run("CALL gds.graph.drop('jobs', false)").consume()
        except Exception:
            pass

        # Project the graph
        s.run("""
        CALL gds.graph.project(
          'jobs',
          {Posting:{properties:['risk']}, Email:{}, Domain:{}, Employer:{}},
          {HAS_EMAIL:{type:'HAS_EMAIL',orientation:'UNDIRECTED'},
           USES_DOMAIN:{type:'USES_DOMAIN',orientation:'UNDIRECTED'},
           POSTED_BY:{type:'POSTED_BY',orientation:'UNDIRECTED'}}
        )
        """).consume()

        # Run Louvain
        s.run("CALL gds.louvain.write('jobs',{writeProperty:'community'})").consume()
