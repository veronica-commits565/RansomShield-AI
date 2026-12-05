from backend.agents.agent_workflow import run_agent_workflow


def test_agents_accept_monitoring_event_schema():
    events = [{"path": f"file{i}.txt", "event_type": "modified", "timestamp": "2026-01-01T00:00:00"} for i in range(15)]
    result = run_agent_workflow(events)
    assert set(result) == {"monitoring", "behaviour", "features", "ml_prediction", "investigation", "risk", "response"}
    assert result["behaviour"]["modified_files"] == 15
    assert 0 <= result["risk"]["risk_score"] <= 100
    assert result["ml_prediction"]["prediction"] in {"Normal", "Suspicious"}


def test_behaviour_and_risk_explain_rapid_renames():
    from datetime import datetime, timezone
    from backend.agents.behaviour_agent import behaviour_agent
    from backend.agents.risk_agent import risk_agent
    stamp = datetime.now(timezone.utc).isoformat()
    events = [{"path": f"doc{i}.txt", "destination": f"doc{i}.demo_locked", "event_type": "renamed", "timestamp": stamp} for i in range(8)]
    behaviour = behaviour_agent(events)
    risk = risk_agent(behaviour)
    assert behaviour["suspicious_behaviour"] is True
    assert risk["risk_score"] >= 55
    assert risk["reasons"]
