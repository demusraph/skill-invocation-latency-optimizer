from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Optional
from enum import IntEnum
import uuid
import time

class PriorityLevel(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class SkillRequest(BaseModel):
    model_config = ConfigDict(frozen=True)
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    skill_name: str
    dependencies: List[str] = Field(default_factory=list)
    priority: PriorityLevel = PriorityLevel.MEDIUM
    deadline_ms: float = Field(gt=0)
    payload: Dict = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)

class ExecutionResult(BaseModel):
    request_id: str
    latency_ms: float
    success: bool
    error_message: Optional[str] = None
    resource_cost: float