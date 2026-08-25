import json
import os

from dotenv import load_dotenv
from google import genai

from app.models.schemas import (
    Claim,
    RetrievedPolicy,
    AgentRecommendation
)


load_dotenv()


class ClaimAgent:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is not configured."
            )

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

    def analyze(
        self,
        claim: Claim,
        policies: list[RetrievedPolicy]
    ) -> AgentRecommendation:

        policy_context = "\n\n".join(
            [
                f"""
Policy ID: {policy.id}
Title: {policy.title}
Policy: {policy.policy_text}
Similarity Score: {policy.similarity_score}
"""
                for policy in policies
            ]
        )

        prompt = f"""
You are an AI assistant that triages returns and warranty claims
for Northwind Outdoor Gear.

Your task is to analyze the customer claim using ONLY the retrieved
company policies provided below.

CLAIM DATA:
Claim ID: {claim.id}
Customer ID: {claim.customer_id}
Item Value USD: {claim.item_value_usd}
Days Since Delivery: {claim.days_since_delivery}
Prior Claims in Last 90 Days: {claim.prior_claims_90d}
Customer Description:
{claim.claim_text}

RETRIEVED COMPANY POLICIES:
{policy_context}

Return a recommendation in JSON format only.

Required JSON format:

{{
    "claim_type": "short description of claim category",
    "recommended_action": "AUTO_APPROVE, DENY, or HUMAN_REVIEW",
    "confidence": 0.0,
    "reasoning": "brief explanation based on retrieved policies",
    "policy_ids": ["relevant policy IDs"]
}}

Rules:
- Do not invent policies.
- Only use the retrieved policies.
- If the information is ambiguous, recommend HUMAN_REVIEW.
- Confidence must be between 0 and 1.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        response_text = response.text.strip()

        if response_text.startswith("```json"):
            response_text = response_text.replace(
                "```json",
                ""
            ).replace(
                "```",
                ""
            ).strip()

        result = json.loads(response_text)

        return AgentRecommendation(
            claim_type=result["claim_type"],
            recommended_action=result["recommended_action"],
            confidence=float(result["confidence"]),
            reasoning=result["reasoning"],
            policy_ids=result["policy_ids"]
        )
    