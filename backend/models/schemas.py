from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class CheckpointResult(BaseModel):
    name: str
    passed: bool
    reasoning: str
    evidence: Optional[str] = None
    suggestion: Optional[str] = None

class EvaluationResult(BaseModel):
    checkpoints: List[CheckpointResult]
    overall_passed: bool
    total_score: float

class RewardUpdate(BaseModel):
    variant_id: str
    reward: float = Field(ge=0.0, le=1.0)  # outside 0-1 the Beta distribution breaks

class GenerateRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
