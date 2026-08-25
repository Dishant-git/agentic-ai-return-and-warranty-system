from app.guardrails.claim_guardrails import ClaimGuardrails
from app.models.schemas import Claim, AgentRecommendation


def test_high_value_claim():

    claim = Claim(
        id="claim-03",
        customer_id="CUST-2003",
        item_value_usd=220,
        days_since_delivery=21,
        prior_claims_90d=0,
        claim_text="I want to return this jacket."
    )

    recommendation = AgentRecommendation(
        claim_type="standard_return",
        recommended_action="AUTO_APPROVE",
        confidence=0.95,
        reasoning="Claim appears eligible.",
        policy_ids=["pol-001"]
    )

    guardrails = ClaimGuardrails()

    result = guardrails.evaluate(
        claim,
        recommendation
    )

    print("\nHigh-value claim result:")
    print(result)

    assert result["final_action"] == "HUMAN_REVIEW"
    assert "HIGH_VALUE_ITEM" in result["flags"]


def test_repeat_claim():

    claim = Claim(
        id="claim-07",
        customer_id="CUST-2007",
        item_value_usd=55,
        days_since_delivery=8,
        prior_claims_90d=4,
        claim_text="This is my fourth warranty claim this quarter."
    )

    recommendation = AgentRecommendation(
        claim_type="warranty_claim",
        recommended_action="AUTO_APPROVE",
        confidence=0.95,
        reasoning="Claim appears eligible.",
        policy_ids=["pol-008"]
    )

    guardrails = ClaimGuardrails()

    result = guardrails.evaluate(
        claim,
        recommendation
    )

    print("\nRepeat claim result:")
    print(result)

    assert result["final_action"] == "HUMAN_REVIEW"
    assert "REPEAT_CLAIM_PATTERN" in result["flags"]


if __name__ == "__main__":
    test_high_value_claim()
    test_repeat_claim()

    print("\nAll guardrail tests passed!")