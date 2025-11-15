"""Agent evaluator for scoring findings and coverage."""
from typing import List, Dict, Any

class AgentEvaluator:
    """Evaluate agent outputs against expected results."""

    def evaluate_correctness(self, findings: List[Dict[str, Any]], expected_count: int) -> float:
        """Evaluate correctness: how many true positives."""
        if expected_count == 0:
            return 1.0 if len(findings) == 0 else 0.5
        accuracy = min(len(findings), expected_count) / expected_count
        return accuracy

    def evaluate_coverage(self, scanned_urls: List[str], discovered_urls: List[str]) -> float:
        """Evaluate coverage: percent of discovered URLs that were scanned."""
        if not discovered_urls:
            return 1.0
        return len(scanned_urls) / len(discovered_urls)

    def evaluate_latency(self, task_durations: List[float], target_latency: float = 2.0) -> float:
        """Evaluate latency: lower is better. Score = 1.0 if all < target, 0 otherwise."""
        if not task_durations:
            return 1.0
        avg = sum(task_durations) / len(task_durations)
        return 1.0 if avg < target_latency else target_latency / avg

    def evaluate_resilience(self, success_count: int, total_count: int) -> float:
        """Evaluate resilience: success rate after restarts."""
        if total_count == 0:
            return 1.0
        return success_count / total_count

    def generate_report(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate evaluation report."""
        return {
            "correctness": self.evaluate_correctness(
                metrics.get("findings", []),
                metrics.get("expected_findings", 0)
            ),
            "coverage": self.evaluate_coverage(
                metrics.get("scanned_urls", []),
                metrics.get("discovered_urls", [])
            ),
            "latency": self.evaluate_latency(
                metrics.get("task_durations", []),
                metrics.get("target_latency", 2.0)
            ),
            "resilience": self.evaluate_resilience(
                metrics.get("success_count", 0),
                metrics.get("total_count", 1)
            ),
        }
