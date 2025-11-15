# Capstone Project — AI-Powered Multi-Agent Security Automation & Reporting System

Short title: Multi-Agent Security Automation & Reporting

This repository is a scaffold for a capstone project that demonstrates an LLM-powered multi-agent system for security reconnaissance, pentesting orchestration, analysis, and reporting.

Core concepts applied:
- Multi-Agent System: parallel recon agents, sequential & loop pentest agents, reporting agents.
- Tools: custom code execution tool, web-scraper tool, OpenAPI tool stubs.
- Sessions & Memory: InMemory session service (Redis or in-memory) and Memory Bank for long-term storage.
- Long-running ops: agents support pause/resume.
- Observability: structured logging, basic metrics hooks (Prometheus client optional), tracing hooks.
- A2A Protocol: minimal signed message envelope for agent-to-agent communication.

See `orchestrator/`, `recon/`, `pentest/`, and `reporting/` for example services and workers.

Quick local demo (requires Docker):

```powershell
# from repository root
docker-compose up -d
# create a session using orchestrator API
curl -X POST "http://localhost:8000/sessions" -H "Content-Type: application/json" -d '{"name":"TestCo","seed_domain":"https://example.com"}'
```

Notes:
- This scaffold includes clear extension points where students can wire real LLMs, enable Google/Bing search APIs, integrate Nmap/ZAP via containers, and replace the in-memory stores with Redis/Postgres/OpenSearch.
- For production use, run scanners inside isolated containers and obey scan authorization and legal limitations.

---

Detailed design and code examples are included in the package files.
