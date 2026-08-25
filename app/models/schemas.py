from typing import List, Optional
from pydantic import BaseModel, Field

class Claim(BaseModel):
    id: str
    customer_id: str
    item_value_usd: float
    days_since_delivery: int
    prior_claims_90d: int
    claim_text: str
    #Optional Fields for MVP
    has_photo_evidence: bool = False
    is_final_sale: Optional[bool] = None
    discount_percentage: Optional[float] = None
    already_settled: bool = False

class RetrievedPolicy(BaseModel):
    id: str
    title: str
    policy_text: str
    confidence_tag: str
    similarity_score: float

class AgentRecommendation(BaseModel):
    claim_type: str
    recommended_action: str
    confidence: float
    reasoning: str
    policy_ids: List[str] = Field(default_factory=list)

class GuardrailResult(BaseModel):
    triggered: bool
    action: Optional[str] = None
    reasons: List[str] = Field(default_factory=list)

class TriageResponse(BaseModel):
    claim_id: str
    claim_type: str
    final_decision: str
    confidence: float
    reasoning: str
    policy_ids: List[str]
    guardrail_triggered: bool
    guardrail_reasons: List[str]
    next_action: str
