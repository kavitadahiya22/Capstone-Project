# Capstone Project: AI-Powered Multi-Agent Security Automation & Reporting System

**Short title:** Multi-Agent Security Automation & Reporting

This capstone demonstrates a full-stack LLM-powered multi-agent system for security reconnaissance, penetration scanning orchestration, analysis, and report generation.

## Core Concepts Implemented

- **Multi-Agent System**: Parallel recon agents, sequential & loop pentest agents, reporting agents
- **Tools**: Custom code execution, web scraper, vulnerability checker, OpenAPI stubs (NVD, WHOIS, OpenSearch)
- **Sessions & Memory**: InMemory session service + MemoryBank long-term storage with context compaction
- **Long-running operations**: Agents support pause/resume via A2A protocol
- **Observability**: Structured JSON logging with session/agent/task IDs; Prometheus metrics hooks; OpenTelemetry support
- **A2A Protocol**: Minimal signed message envelope (HMAC-SHA256) for agent-to-agent communication

## System Architecture

```text
┌────────────────┐          ┌─────────────────┐         ┌──────────────────┐
│  Frontend UI   │ ─HTTP──> │ API Gateway     │ <────-> │ InMemory Session │
│  (React/CLI)   │          │ (FastAPI)       │         │ Service          │
└────────────────┘          └─────────────────┘         └──────────────────┘
                                    │                            │
                                    ├─ A2A / MCP ────────────────┤
                                    │                            │
                            ┌───────▼─────────┐      ┌──────────▼───────┐
                            │ Orchestrator    │      │ Memory Bank      │
                            │ (Session Mgr,   │      │ (Findings DB)    │
                            │  A2A Router)    │      │ (Postgres/Redis) │
                            └─────────────────┘      └──────────────────┘
                                    │
                 ┌──────────────┬────┼────┬──────────────┐
                 │              │         │              │
         ┌───────▼─────┐ ┌─────▼────┐ ┌─▼───────┐ ┌────▼──────┐
         │ Recon Agent │ │ Pentest  │ │Analysis │ │ Reporting│
         │ (parallel)  │ │ Agent    │ │Agent    │ │ Agent    │
         │             │ │(seq+loop)│ │(enricher)│ │(JSON+PDF)│
         └─────────────┘ └──────────┘ └────────┘ └──────────┘
```

**Key services:**

- **orchestrator/main.py**: FastAPI endpoint managing sessions, routing A2A messages, providing control (pause/resume/report)
- **recon/worker.py**: Discovers URLs and metadata from seed domains using web scraper + search tools
- **pentest/worker.py**: Sequentially scans discovered targets in a loop, with pause/resume support
- **reporting/main.py**: Aggregates findings and generates JSON/PDF reports
- **capstone/**: Core libraries (logger, memory, mcp, tools, evaluator)

## Quick Start (Local Docker)

### Prerequisites

- Docker and docker-compose installed
- ~2 GB free disk space

### Run locally (PowerShell)

```powershell
# Clone or navigate to repo
cd "c:\Users\Kavit\Desktop\capstone project"

# Build and start services
docker-compose up --build

# In another terminal, create a session
$body = @{
    name = "TestCo"
    seed_domain = "https://example.com"
} | ConvertTo-Json

curl -X POST "http://localhost:8000/sessions" `
  -Headers @{"Content-Type"="application/json"} `
  -Body $body

# Get session status
curl "http://localhost:8000/sessions/{session_id}"

# Request report generation
curl -X POST "http://localhost:8000/sessions/{session_id}/report"

# Pause/resume scanning
curl -X POST "http://localhost:8000/sessions/{session_id}/control" `
  -Headers @{"Content-Type"="application/json"} `
  -Body '{"action":"pause"}'

curl -X POST "http://localhost:8000/sessions/{session_id}/control" `
  -Headers @{"Content-Type"="application/json"} `
  -Body '{"action":"resume"}'
```

### Stop services

```powershell
docker-compose down
```

## Project Structure

```text
capstone/
├── README.md (this file)
├── requirements.txt
├── docker-compose.yml
├── prometheus.yml
├── .env.example
├── capstone/
│   ├── __init__.py
│   ├── logger.py           # Structured logging
│   ├── memory.py           # InMemorySessionService + MemoryBank
│   ├── mcp.py              # A2A Protocol + message router
│   ├── tools.py            # Custom, built-in, and OpenAPI tools
│   ├── evaluator.py        # Agent evaluation metrics
│   └── README.md
├── orchestrator/
│   ├── main.py             # FastAPI orchestrator
│   └── Dockerfile
├── recon/
│   ├── worker.py           # Recon agent worker
│   └── Dockerfile
├── pentest/
│   ├── worker.py           # Pentest agent worker (loop + pause/resume)
│   └── Dockerfile
└── reporting/
    ├── main.py             # Reporting agent FastAPI
    └── Dockerfile
```

## Configuration

Copy `.env.example` to `.env` and customize:

```powershell
cp .env.example .env
```

Edit `.env` to set:

- `REDIS_HOST`, `REDIS_PORT`: Redis connection (for production deployment)
- `LOG_LEVEL`: INFO, DEBUG, etc.
- `OTEL_ENABLED`: Enable OpenTelemetry tracing (requires OTEL_EXPORTER_OTLP_ENDPOINT)

## Key Features

### 1. Session Management

Each scanning session is isolated and persists its state in the InMemory session service:

- Discovered targets
- Scan results and findings
- Control state (paused/running)
- Metadata (company name, seed domain)

### 2. Pause/Resume Scanning

Long-running scans support pause/resume via A2A control messages:

```powershell
# Pause
curl -X POST "http://localhost:8000/sessions/{session_id}/control" `
  -Body '{"action":"pause"}'

# Resume
curl -X POST "http://localhost:8000/sessions/{session_id}/control" `
  -Body '{"action":"resume"}'
```

### 3. Structured Logging

All logs are output as JSON with context fields:

```json
{
  "timestamp": "2025-01-15T10:30:00.123456",
  "level": "INFO",
  "logger": "capstone",
  "message": "Session created: abc-123",
  "session_id": "abc-123",
  "agent_name": "recon"
}
```

### 4. A2A Protocol (Agent-to-Agent)

Agents communicate via signed message envelopes:

```python
msg = A2AMessage(
    sender="orchestrator",
    recipient="recon",
    msg_type="command",
    payload={"action": "start_discovery", "seed": "https://example.com"},
    session_id="session-id"
)
mcp.send(msg)  # MCP routes to recipient's queue
```

### 5. Memory & Context Compaction

Long-term findings are stored in MemoryBank. Before sending large context to LLM:

```python
compacted = compact_context(session_history, max_tokens=1000)
# Summarizes old items into "[...N earlier items...]" to fit token limits
```

### 6. Tools

- **CodeExecutionTool**: Run Python code in subprocess (demo; use containers in production)
- **WebScraperTool**: Extract links and metadata from URLs
- **VulnerabilityCheckTool**: Pattern-based vulnerability detection
- **OpenAPITool** stubs: NVD, WHOIS, OpenSearch (replace with real API calls)
- **GoogleSearchTool** stub: Web search (integrate with Google Custom Search API)

### 7. Evaluation

The `AgentEvaluator` scores agent performance on:

- **Correctness**: accuracy of findings vs expected
- **Coverage**: percent of discovered URLs that were scanned
- **Latency**: average scan time per target
- **Resilience**: success rate after restarts

## Extending the Capstone

### Wire Real LLM

Edit `capstone/agents.py` to call a real LLM client (e.g., OpenAI, Azure):

```python
import openai

def call_llm(prompt: str) -> str:
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response["choices"][0]["message"]["content"]
```

### Enable Real Scanning Tools

In `pentest/worker.py`, replace the simulated scan with real tools:

```python
import subprocess

def scan_with_nmap(target: str):
    result = subprocess.run(["nmap", "-sV", target], capture_output=True)
    return result.stdout.decode()

def scan_with_zap(target: str):
    # Use OWASP ZAP API
    pass
```

### Use Redis Instead of In-Memory

In production, replace `InMemorySessionService` with Redis:

```python
import redis

class RedisSessionService:
    def __init__(self):
        self.redis = redis.Redis(host="redis", port=6379, db=0)
    
    def create_session(self, session_id: str, metadata=None):
        self.redis.hset(f"session:{session_id}", mapping=metadata or {})
```

### Enable Observability

Uncomment dependencies in `requirements.txt` and wire OpenTelemetry:

```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("scan_target") as span:
    span.set_attribute("target", url)
    # scan logic
```

### Scale with Kubernetes

Use Kubernetes manifests in `k8s/` (create if needed) to scale workers:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pentest-worker
spec:
  replicas: 5
  # ...
```

## Observability

### Logging

All services output structured JSON logs. Collect with `docker logs` or integrate with ELK/Grafana Loki:

```powershell
docker logs capstone-orchestrator
```

### Metrics

Optional Prometheus metrics are exposed on `/metrics` endpoints. Start Prometheus from docker-compose:

```text
http://localhost:9090
```

### Tracing

Optional OpenTelemetry tracing. Set `OTEL_ENABLED=true` in `.env` and configure an OTLP exporter (e.g., Jaeger).

## Common Tasks

### Run a demo scan

```powershell
# 1. Start services
docker-compose up -d

# 2. Create session
$resp = curl -X POST "http://localhost:8000/sessions" `
  -Headers @{"Content-Type"="application/json"} `
  -Body '{"name":"Demo","seed_domain":"https://example.com"}'

# Extract session_id and save it
$session_id = ($resp | ConvertFrom-Json).session_id

# 3. Wait for recon and pentest to complete (20-30 seconds)
Start-Sleep -Seconds 30

# 4. Generate report
curl -X POST "http://localhost:8000/sessions/$session_id/report"

# 5. View report
Get-Content "/tmp/report_$session_id.json" | ConvertFrom-Json | Format-List
```

### Pause mid-scan, then resume

```powershell
# Pause
curl -X POST "http://localhost:8000/sessions/$session_id/control" `
  -Body '{"action":"pause"}'

# Wait
Start-Sleep -Seconds 10

# Resume
curl -X POST "http://localhost:8000/sessions/$session_id/control" `
  -Body '{"action":"resume"}'
```

### Check agent logs

```powershell
docker logs capstone-recon
docker logs capstone-pentest
docker logs capstone-orchestrator
```

## Testing & Evaluation

Run evaluation on known test targets:

```python
from capstone.evaluator import AgentEvaluator

evaluator = AgentEvaluator()
metrics = {
    "findings": test_findings,
    "expected_findings": 5,
    "scanned_urls": test_urls,
    "discovered_urls": test_urls,
    "task_durations": [1.2, 1.5, 2.1],
}
report = evaluator.generate_report(metrics)
print(report)
# {"correctness": 1.0, "coverage": 1.0, "latency": 0.9, "resilience": 1.0}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Redis connection refused | Ensure `docker-compose up -d` completed and redis container is healthy: `docker ps` |
| Orchestrator not responding | Check logs: `docker logs capstone-orchestrator` |
| Recon agent not discovering targets | Verify internet connectivity and seed domain is reachable |
| Report generation fails | Check `/tmp/report_*.json` exists and reporting agent is running |

## Production Checklist

- [ ] Replace in-memory stores with Redis/Postgres
- [ ] Integrate real LLM (OpenAI, Azure, etc.)
- [ ] Add real scanning tools (nmap, ZAP) in isolated containers
- [ ] Enable TLS/mTLS for A2A messages
- [ ] Configure Prometheus scrape targets
- [ ] Set up ELK or Grafana Loki for centralized logging
- [ ] Use Kubernetes Secrets for API keys
- [ ] Add rate-limiting and authorization checks
- [ ] Document legal/ethical scanning policies
- [ ] Set up automated backups for Memory Bank

## References

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [OpenTelemetry](https://opentelemetry.io/)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [Kubernetes Best Practices](https://kubernetes.io/docs/concepts/configuration/overview/)

---

**License**: MIT (for educational use)

**Author**: Capstone project scaffold

**Last Updated**: November 2025
