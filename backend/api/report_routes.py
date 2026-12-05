from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import backend.api.monitoring_routes as monitoring
from backend.agents.agent_workflow import run_agent_workflow
from backend.reports.report_generator import generate_report

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/summary")
def report_summary():
    events = monitoring.event_handler.get_events()
    workflow = run_agent_workflow(events) if events else None
    risk = workflow["risk"] if workflow else {"risk_level": "LOW", "risk_score": 0, "reasons": ["No events recorded"]}
    return {"event_count": len(events), "risk": risk, "events": events[:10], "workflow": workflow}

@router.get("/download")
def download_report():
    events = monitoring.event_handler.get_events()
    workflow = run_agent_workflow(events) if events else None
    risk = workflow["risk"] if workflow else {"risk_level": "LOW", "risk_score": 0, "reasons": ["No events recorded"]}
    folder = str(monitoring.monitor.folder) if monitoring.monitor else None
    pdf = generate_report(events, risk, workflow=workflow, folder=folder, started_at=monitoring.monitor_started_at)
    return StreamingResponse(pdf, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=ransomshield-security-report.pdf"})
