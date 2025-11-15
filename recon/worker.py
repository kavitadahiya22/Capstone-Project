"""Recon Agent Worker: discovers URLs and metadata in parallel."""
import time
from typing import List, Dict, Any, Optional
from capstone.mcp import MCP, A2AMessage
from capstone.memory import InMemorySessionService
from capstone.tools import WebScraperTool, GoogleSearchTool
from capstone.logger import setup_logging

log = setup_logging()
mcp = MCP()
session_svc = InMemorySessionService()
scraper = WebScraperTool()
search = GoogleSearchTool()

def discover_targets(seed_domain: str, session_id: str) -> List[str]:
    """Discover URLs from seed domain and search results."""
    targets: List[str] = []
    
    # Scrape seed domain
    log.info(f"Scraping seed domain: {seed_domain}", extra={"session_id": session_id, "agent_name": "recon"})
    scrape_result = scraper.scrape(seed_domain)
    if "links" in scrape_result:
        targets.extend(scrape_result["links"])
    
    # Search for related URLs
    log.info(f"Searching for targets related to: {seed_domain}", extra={"session_id": session_id})
    search_results = search.search(seed_domain, num_results=5)
    for result in search_results:
        targets.append(result["link"])
    
    targets = list(set(targets))[:20]  # Limit to 20 unique targets
    log.info(f"Discovered {len(targets)} targets", extra={"session_id": session_id})
    return targets

def run_worker():
    """Main worker loop: listen for discovery requests."""
    log.info("Recon worker started, listening for commands...")
    
    # For demo: simulate receiving a command every 10 seconds
    while True:
        # In production, listen via Redis pub/sub or HTTP polling
        # For now, check for messages via MCP
        msg: Optional[Dict[str, Any]] = mcp.receive("recon", timeout=1.0)
        if msg and msg.get("type") == "command" and msg.get("payload", {}).get("action") == "start_discovery":
            session_id: Optional[str] = msg.get("session_id")
            seed: Optional[str] = msg.get("payload", {}).get("seed")
            
            if session_id and seed:
                targets = discover_targets(seed, session_id)
                
                # Store in session
                session_svc.create_session(session_id) if not session_svc.get_session(session_id) else None
                session_svc.set_value(session_id, "discovered_targets", targets)
                
                # Send targets_ready event
                reply = A2AMessage(
                    sender="recon",
                    recipient="orchestrator",
                    msg_type="event",
                    payload={"event": "targets_ready", "count": len(targets), "targets": targets},
                    session_id=session_id
                )
                mcp.send(reply)
                log.info(f"Targets ready for session {session_id}: {len(targets)} found", extra={"session_id": session_id})
        
        time.sleep(0.5)

if __name__ == "__main__":
    run_worker()
