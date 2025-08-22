import re

EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}")
RED_FLAGS = [
    r"pay\s*(up\s*front|upfront)|training fee|equipment fee|processing fee",
    r"(bitcoin|crypto|gift ?card|western union|moneygram)",
    r"(telegram|whatsapp|text\s+only|message\s+on\s+whatsapp)",
    r"instant hire|no interview|immediate start",
    r"work from home\s*(and)?\s*earn|earn \$?\d{3,} per (week|day)|make money fast",
    r"click (the )?link|fill.*(google form|form link)"
]


FREE_EMAIL_DOMAINS = {"gmail.com","yahoo.com","outlook.com","hotmail.com","proton.me"}

def extract(text: str):
    text = text or ""
    emails = list(set(EMAIL_RE.findall(text)))
    phones = list(set(PHONE_RE.findall(text)))
    flags  = {f"flag_{i}": int(re.search(p, text, re.I) is not None) for i,p in enumerate(RED_FLAGS)}
    domains = list({e.split("@")[-1].lower() for e in emails if "@" in e})
    free_domain = any(d in FREE_EMAIL_DOMAINS for d in domains)
    short_desc = len(text) < 200
    return {"emails":emails, "phones":phones, "domains":domains, "free_domain":int(free_domain), "short_desc":int(short_desc), **flags}
