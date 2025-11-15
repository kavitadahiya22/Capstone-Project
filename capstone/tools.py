"""Custom tools, built-in tools, and OpenAPI stubs."""
import subprocess
import requests
from typing import Dict, Any, List
import re

class CodeExecutionTool:
    """Execute Python code safely (demo; use containers in production)."""
    def run(self, code: str) -> Dict[str, Any]:
        try:
            result = subprocess.run(["python", "-c", code], capture_output=True, text=True, timeout=5)
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "success": result.returncode == 0,
            }
        except subprocess.TimeoutExpired:
            return {"error": "timeout", "success": False}
        except Exception as e:
            return {"error": str(e), "success": False}

class WebScraperTool:
    """Simple web scraper to extract links and metadata."""
    def scrape(self, url: str) -> Dict[str, Any]:
        try:
            resp = requests.get(url, timeout=5)
            links = set()
            # extract href attributes (naive regex)
            for match in re.finditer(r'href=["\']([^"\']+)["\']', resp.text):
                link = match.group(1)
                if link.startswith('http'):
                    links.add(link)
            # extract title
            title_match = re.search(r'<title>([^<]+)</title>', resp.text, re.IGNORECASE)
            title = title_match.group(1) if title_match else "N/A"
            return {
                "url": url,
                "title": title,
                "links": list(links)[:10],
                "status_code": resp.status_code,
            }
        except Exception as e:
            return {"url": url, "error": str(e)}

class VulnerabilityCheckTool:
    """Simple pattern-based vulnerability checker."""
    def check(self, url: str, content: str = "") -> Dict[str, Any]:
        findings = []
        # Example patterns (students extend with real checks)
        if "admin" in url.lower():
            findings.append({"type": "potential_admin", "severity": "medium", "url": url})
        if "password" in content.lower():
            findings.append({"type": "password_in_content", "severity": "high", "url": url})
        if re.search(r'[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}', content):
            findings.append({"type": "exposed_ip", "severity": "medium", "url": url})
        return {"url": url, "findings": findings}

class OpenAPITool:
    """Stub for OpenAPI-backed tools (e.g., NVD, WHOIS, OpenSearch)."""
    def call_nvd(self, keyword: str) -> Dict[str, Any]:
        """Stub: query NVD for vulnerabilities. Replace with real API call."""
        return {"keyword": keyword, "results": [{"id": "CVE-demo", "description": "Demo vulnerability"}]}

    def call_whois(self, domain: str) -> Dict[str, Any]:
        """Stub: WHOIS lookup. Replace with real WHOIS client."""
        return {"domain": domain, "registrar": "Demo Registrar", "created": "2020-01-01"}

    def call_opensearch(self, query: str) -> Dict[str, Any]:
        """Stub: index or search OpenSearch. Replace with real client."""
        return {"query": query, "hits": 0}

class GoogleSearchTool:
    """Stub: Google Custom Search. Replace with real API."""
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Stub search results."""
        return [
            {"title": f"Result {i+1}", "link": f"https://example.com/{i+1}", "snippet": f"Info about {query}"}
            for i in range(num_results)
        ]
