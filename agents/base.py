from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import uuid
import time


class AgentStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentMessage:
    sender: str
    receiver: str
    content: Any
    message_type: str = "default"
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentState:
    agent_id: str
    status: AgentStatus
    memory: Dict[str, Any] = field(default_factory=dict)
    outputs: List[Any] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


class BaseAgent(ABC):
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.agent_id = str(uuid.uuid4())[:8]
        self.state = AgentState(
            agent_id=self.agent_id,
            status=AgentStatus.IDLE
        )
        self.message_queue: List[AgentMessage] = []
        self.subscribers: List['BaseAgent'] = []

    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def subscribe(self, agent: 'BaseAgent'):
        if agent not in self.subscribers:
            self.subscribers.append(agent)

    def unsubscribe(self, agent: 'BaseAgent'):
        if agent in self.subscribers:
            self.subscribers.remove(agent)

    async def send_message(self, receiver: 'BaseAgent', content: Any, message_type: str = "default"):
        message = AgentMessage(
            sender=self.name,
            receiver=receiver.name,
            content=content,
            message_type=message_type
        )
        receiver.message_queue.append(message)
        return message

    def broadcast(self, content: Any, message_type: str = "default"):
        for subscriber in self.subscribers:
            message = AgentMessage(
                sender=self.name,
                receiver=subscriber.name,
                content=content,
                message_type=message_type
            )
            subscriber.message_queue.append(message)

    def get_messages(self, clear: bool = True) -> List[AgentMessage]:
        messages = self.message_queue.copy()
        if clear:
            self.message_queue.clear()
        return messages

    def update_state(self, status: AgentStatus, **kwargs):
        self.state.status = status
        for key, value in kwargs.items():
            if hasattr(self.state, key):
                setattr(self.state, key, value)

    def add_to_memory(self, key: str, value: Any):
        self.state.memory[key] = value

    def get_from_memory(self, key: str) -> Any:
        return self.state.memory.get(key)

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name}, id={self.agent_id}, status={self.state.status.value})"
