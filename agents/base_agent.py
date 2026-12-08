"""Base Agent class defining messaging protocol and common lifecycle."""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import time


class BaseAgent(ABC):
    """Abstract base class for all campus agents."""

    def __init__(self, name: str, role: str, description: str):
        self.name = name
        self.role = role
        self.description = description
        self.logs: List[Dict[str, Any]] = []

    def log(self, message: str, level: str = "INFO", details: Any = None) -> None:
        """Record an internal thought or inter-agent dispatch log."""
        self.logs.append({
            "timestamp": time.strftime("%H:%M:%S"),
            "agent": self.name,
            "role": self.role,
            "level": level,
            "message": message,
            "details": details,
        })

    def clear_logs(self) -> None:
        """Reset agent logs."""
        self.logs.clear()

    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming query context and return response payload."""
        pass
