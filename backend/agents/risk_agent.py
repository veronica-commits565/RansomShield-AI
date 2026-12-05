def risk_agent(behaviour):
    recent = behaviour.get("recent_60s", {})
    renamed = int(recent.get("renamed", behaviour.get("renamed_files", 0)))
    modified = int(recent.get("modified", behaviour.get("modified_files", 0)))
    deleted = int(recent.get("deleted", behaviour.get("deleted_files", 0)))
    suspicious_extensions = len(behaviour.get("suspicious_extensions", []))
    score = min(100, renamed * 10 + max(0, modified - 15) * 1.4 + max(0, deleted - 8) * 1.2 + suspicious_extensions * 12)
    level = "CRITICAL" if score >= 80 else "HIGH" if score >= 55 else "MEDIUM" if score >= 30 else "LOW"
    reasons = list(behaviour.get("reasons", []))
    if not reasons:
        reasons.append("No strong high-volume file activity indicator was found in the captured events")
    return {"risk_score": round(score), "risk_level": level, "reasons": reasons,
            "score_basis": "Recent event counts and suspicious-looking filename extensions; educational heuristic only"}
