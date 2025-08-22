def rules_score(features: dict) -> float:
    s=0.0
    if features.get("free_domain"): s += 0.8
    s += 0.7 * features.get("flag_0",0)  # upfront fees
    s += 1.0 * features.get("flag_1",0)  # crypto/gift cards
    s += 0.5 * features.get("flag_2",0)  # telegram/whatsapp
    s += 0.6 * features.get("flag_3",0)  # instant hire
    if features.get("short_desc"): s += 0.3
    return min(s, 5.0)
