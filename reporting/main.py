"""Reporting Agent: generates JSON and PDF reports."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import time
from capstone.memory import InMemorySessionService, MemoryBank
from capstone.mcp import MCP
from capstone.logger import setup_logging

app = FastAPI(title="Reporting Agent")
log = setup_logging()

session_svc = InMemorySessionService()
memory_bank = MemoryBank()
mcp = MCP()

class ReportRequest(BaseModel):
    session_id: str

@app.post('/report')
def build_report(req: ReportRequest):
    """Build a report from session findings."""
    session_id = req.session_id
    session = session_svc.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")
    
    log.info(f"Building report for session {session_id}", extra={"session_id": session_id, "agent_name": "reporting"})
    
    # Retrieve findings from memory
    findings = memory_bank.recall(f"findings_{session_id}", limit=100)
    
    # Build report structure
    report = {
        "session_id": session_id,
        "generated_at": time.time(),
        "summary": {
            "total_findings": len(findings),
            "high_severity": sum(1 for f in findings if any(
                fnd.get("severity") == "high" for fnd in f.get("record", {}).get("findings", [])
            )),
            "medium_severity": sum(1 for f in findings if any(
                fnd.get("severity") == "medium" for fnd in f.get("record", {}).get("findings", [])
            )),
        },
        "findings": [f.get("record") for f in findings],
    }
    
    # In production: render to PDF with WeasyPrint or wkhtmltopdf
    # For demo: save JSON
    report_path = f"/tmp/report_{session_id}.json"
    with open(report_path, "w") as fh:
        json.dump(report, fh, indent=2, default=str)
    
    log.info(f"Report saved to {report_path}", extra={"session_id": session_id})
    
    return {"session_id": session_id, "report_path": report_path, "findings_count": len(findings)}

@app.on_event("startup")
async def startup():
    log.info("Reporting agent started")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
