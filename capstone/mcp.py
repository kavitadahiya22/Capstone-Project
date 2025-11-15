"""A2A (Agent-to-Agent) Protocol: simple signed message envelope."""
import uuid
import hmac
import hashlib
import json
from datetime import datetime
from typing import Dict, Any

class A2AMessage:
    """Message envelope for agent-to-agent communication."""
    def __init__(self, sender: str, recipient: str, msg_type: str, payload: Dict[str, Any], session_id: str = None, secret: str = "dev-secret"):
        self.msg_id = str(uuid.uuid4())
        self.sender = sender
        self.recipient = recipient
        self.msg_type = msg_type  # "command", "event", "response"
        self.payload = payload
        self.session_id = session_id or ""
        self.timestamp = datetime.utcnow().isoformat()
        self.secret = secret
        self.signature = self._compute_signature()

    def _compute_signature(self) -> str:
        """Compute HMAC-SHA256 signature."""
        msg_str = f"{self.msg_id}{self.sender}{self.recipient}{self.timestamp}"
        return hmac.new(self.secret.encode(), msg_str.encode(), hashlib.sha256).hexdigest()

    def to_dict(self) -> Dict:
        """Serialize to dict."""
        return {
            "msg_id": self.msg_id,
            "from": self.sender,
            "to": self.recipient,
            "type": self.msg_type,
            "session_id": self.session_id,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "signature": self.signature,
        }

    @staticmethod
    def verify(msg_dict: Dict, secret: str = "dev-secret") -> bool:
        """Verify message signature."""
        sig = msg_dict.get("signature", "")
        msg_str = f"{msg_dict.get('msg_id', '')}{msg_dict.get('from', '')}{msg_dict.get('to', '')}{msg_dict.get('timestamp', '')}"
        expected = hmac.new(secret.encode(), msg_str.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(sig, expected)

class MCP:
    """Message Control Plane for routing A2A messages (in-memory demo)."""
    def __init__(self, secret: str = "dev-secret"):
        self.queues: Dict[str, list] = {}
        self.secret = secret

    def send(self, msg: A2AMessage):
        """Send a message to recipient queue."""
        if msg.recipient not in self.queues:
            self.queues[msg.recipient] = []
        self.queues[msg.recipient].append(msg.to_dict())

    def receive(self, recipient: str, timeout: float = 0.1):
        """Receive next message for recipient."""
        if recipient not in self.queues or not self.queues[recipient]:
            return None
        return self.queues[recipient].pop(0)

    def drain(self, recipient: str) -> list:
        """Drain all messages for recipient."""
        msgs = self.queues.get(recipient, [])
        self.queues[recipient] = []
        return msgs
