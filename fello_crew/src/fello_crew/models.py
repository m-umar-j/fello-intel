from pydantic import BaseModel, Field
from typing import List, Optional

class AccountIntelligence(BaseModel):
    company_name: str
    domain: str
    industry: str
    company_size: int
    headquarters: str
    funding_summary: str
    annual_revenue: str
    likely_persona: str
    leadership_team: List[str]
    intent_score: float = Field(..., ge=0, le=10)
    intent_stage: str
    ai_summary: str
    recommended_sales_actions: List[str]
    tech_stack: List[str]