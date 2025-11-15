"""Orchestrator: session manager, A2A router, and agent hub."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid
import time
import json
from capstone.memory import InMemorySessionService
from capstone.mcp import MCP, A2AMessage
from capstone.logger import setup_logging

app = FastAPI(title="Agent Orchestrator")
log = setup_logging()

# In-memory stores (use Redis/Postgres in production)
session_svc = InMemorySessionService()
mcp = MCP()

class SessionCreate(BaseModel):
    name: str
    seed_domain: str

class PauseResumeRequest(BaseModel):
    action: str  # "pause" or "resume"

@app.post('/sessions')
def create_session(req: SessionCreate):
    """Create a new scanning session."""
    session_id = str(uuid.uuid4())
    session_svc.create_session(session_id, {"name": req.name, "seed_domain": req.seed_domain})
    log.info(f"Session created: {session_id}", extra={"session_id": session_id})

    # Publish recon_requests event via MCP
    msg = A2AMessage(
        sender="orchestrator",
        recipient="recon",
        msg_type="command",
        payload={"action": "start_discovery", "seed": req.seed_domain},
        session_id=session_id
    )
    mcp.send(msg)

    return {"session_id": session_id, "status": "created"}

@app.get('/sessions/{session_id}')
def get_session(session_id: str):
    """Retrieve session state."""
    session = session_svc.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")
    return session

@app.post('/sessions/{session_id}/control')
def control_session(session_id: str, req: PauseResumeRequest):
    """Pause or resume a session's scanning."""
    session = session_svc.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")

    # Send control message to pentest agent
    msg = A2AMessage(
        sender="orchestrator",
        recipient="pentest",
        msg_type="command",
        payload={"action": req.action},
        session_id=session_id
    )
    mcp.send(msg)
    log.info(f"Session {session_id} paused/resumed: {req.action}")

    return {"session_id": session_id, "action": req.action}

@app.post('/sessions/{session_id}/report')
def generate_report(session_id: str):
    """Request report generation."""
    session = session_svc.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")

    # Send report request to reporting agent
    msg = A2AMessage(
        sender="orchestrator",
        recipient="reporting",
        msg_type="command",
        payload={"action": "generate_report"},
        session_id=session_id
    )
    mcp.send(msg)

    return {"session_id": session_id, "status": "report_requested"}

@app.post('/messages/receive')
def receive_messages(recipient: str):
    """Retrieve pending messages for an agent."""
    msgs = mcp.drain(recipient)
    return {"messages": msgs}

@app.on_event("startup")
async def startup():
    log.info("Orchestrator started")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
