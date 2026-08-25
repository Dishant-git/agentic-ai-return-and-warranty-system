from app.models.schemas import Claim, AgentRecommendation


class ClaimGuardrails:

    HIGH_VALUE_THRESHOLD = 200
    REPEAT_CLAIM_THRESHOLD = 4
    MIN_CONFIDENCE = 0.80

    def evaluate(
        self,
        claim,
        recommendation,
        policies
    ):

        flags = []

        # Guardrail 1: High-value claim
        if claim.item_value_usd >= self.HIGH_VALUE_THRESHOLD:
            flags.append(
                "HIGH_VALUE_ITEM"
            )

        # Guardrail 2: Suspicious claim history
        if claim.prior_claims_90d >= self.REPEAT_CLAIM_THRESHOLD:
            flags.append(
                "REPEAT_CLAIM_PATTERN"
            )

        # Guardrail 3: Low model confidence
        if recommendation.confidence < self.MIN_CONFIDENCE:
            flags.append(
                "LOW_CONFIDENCE"
            )

        final_sale_policy = any(
            policy.id == "pol-003"
            for policy in policies
        )

        if final_sale_policy:
            return {
                "final_action": "DENY",
                "guardrail_triggered": True,
                "flags": ["FINAL_SALE_EXCLUSION"]
            }

        # Any guardrail violation forces human review
        if flags:

            return {
                "final_action": "HUMAN_REVIEW",
                "guardrail_triggered": True,
                "flags": flags
            }

        # No guardrail violation
        return {
            "final_action": recommendation.recommended_action,
            "guardrail_triggered": False,
            "flags": []
        }