# 🛡️ Capstone Project Card

## AI-Powered Multi-Agent Security Automation & Reporting System

### Quick Overview
A full-stack demonstration of an LLM-powered multi-agent system for automated security reconnaissance, penetration testing orchestration, analysis, and professional report generation.

### 🎯 Key Features
- **Multi-Agent Architecture**: Parallel recon, sequential scanning, intelligent reporting
- **Intelligent Agents**: LLM-powered decision making with pause/resume support
- **Advanced Tools**: Web scraping, vulnerability checking, OpenAPI integrations
- **Session Management**: Persistent state with InMemory + long-term Memory Bank
- **A2A Protocol**: Secure agent-to-agent communication with HMAC-SHA256
- **Observability**: Structured JSON logging, Prometheus metrics, OpenTelemetry support
- **Production-Ready**: Docker containerization, scalable architecture

### 📊 Capabilities
| Capability | Status |
|------------|--------|
| Parallel Discovery | ✅ Active |
| Sequential Scanning | ✅ Active |
| Loop Agents | ✅ Active |
| Long-Running Ops | ✅ Pause/Resume |
| Custom Tools | ✅ Code Exec, Web Scrape, Vuln Check |
| OpenAPI Tools | ✅ NVD, WHOIS, OpenSearch stubs |
| Session Memory | ✅ InMemory Service |
| Long-term Memory | ✅ Memory Bank |
| Context Compaction | ✅ Token-aware |
| Agent Evaluation | ✅ Metrics-based |

### 🚀 Quick Start
```powershell
cd "c:\Users\Kavit\Desktop\capstone project"
docker-compose up --build
# Create session via API at http://localhost:8000
```

### 📁 Project Structure
```
capstone/               # Core agents & tools package
orchestrator/          # FastAPI session manager
recon/                 # Parallel discovery worker
pentest/               # Sequential + loop scanning
reporting/             # JSON/PDF report generation
```

### 🔧 Tech Stack
- **Framework**: FastAPI, Python 3.10+
- **Async**: asyncio, threading
- **Architecture**: Multi-process, containerized
- **Communication**: A2A Protocol (HMAC-SHA256)
- **Storage**: Redis (sessions), Postgres (long-term)
- **Observability**: Prometheus, OpenTelemetry, Structured Logging

### 📈 Use Cases
✓ Security automation workflows  
✓ Multi-target vulnerability assessment  
✓ Penetration testing orchestration  
✓ Findings aggregation & reporting  
✓ Agent learning & context engineering  
✓ API-driven security scanning  

### 🎓 Learning Concepts
This capstone teaches:
- Multi-agent system design patterns
- Long-running async operations with pause/resume
- Session state management across distributed agents
- Context compaction for LLM token optimization
- A2A protocol design & security
- Observability in microservices
- Production containerization

### 📝 API Examples

**Create Session**
```bash
curl -X POST http://localhost:8000/sessions \
  -H "Content-Type: application/json" \
  -d '{"name":"TestCo","seed_domain":"https://example.com"}'
```

**Pause/Resume**
```bash
curl -X POST http://localhost:8000/sessions/{id}/control \
  -d '{"action":"pause"}'
```

**Get Report**
```bash
curl http://localhost:8000/sessions/{id}
```

---

**License**: MIT (Educational Use)  
**Last Updated**: November 2025  
**Status**: Production-Ready Scaffold
