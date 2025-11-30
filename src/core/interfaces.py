from abc import ABC, abstractmethod
from typing import Any, Dict

class Agent(ABC):
    """Base interface for all agents in the system."""
    
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def process(self, input_data: Any) -> Any:
        """Process the input data and return the result."""
        pass

    def log(self, message: str, level: str = "INFO"):
        """Basic logging (can be enhanced with proper observability later)."""
        print(f"[{level}] [{self.name}] {message}")
