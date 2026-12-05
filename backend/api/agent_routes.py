from fastapi import APIRouter
from backend.api.monitoring_routes import event_handler
from backend.agents.agent_workflow import run_agent_workflow

router = APIRouter(prefix="/agents", tags=["Five-agent analysis"])

@router.post("/analyse")
def analyse_events():
    events = list(reversed(event_handler.get_events()))
    if not events:
        return {"message": "No events yet. Start monitoring and make a few file changes first.", "workflow": None}
    return {"message": "Five-agent analysis completed", "workflow": run_agent_workflow(events)}
