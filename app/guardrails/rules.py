from app.models.schemas import Claim, GuardrailResult

HIGH_VALUE_THRESHOLD = 150,
SUSPICIOUS_CLAIM_THRESHOLD = 3,
WARRANTY_PHOTO_THRESHOLD = 75

def apply_guardrails(
        claim: Claim,
        claim_type: str
) -> GuardrailResult:

    reasons = []

    #Guardrail 1: Already Processed
    if claim.already_settled:
        return GuardrailResult(
            triggered=True,
            actions="HUMAN_REVIEW",
            reasons=[
                "Claim appears to have already been settled. "
                "Duplicate processing must be prevented."
            ]
        )

    #Guardrail 2: High-value item
    if claim.item_value_usd >= HIGH_VALUE_THRESHOLD:
        reasons.append(
            f"Item value ${claim.item_value_usd} is at or above "
            f"the ${HIGH_VALUE_THRESHOLD} manual review threshold."
        )

    #Guardrail 3: Suspicious/repeat claims
    if claim.prior_claims_90d > SUSPICIOUS_CLAIM_THRESHOLD:
        reasons.append(
            f"Customer has {claim.prior_claims_90d} prior claims "
            f"in the last 90 days."
        )

    #Guardrail 4: Final sale
    if claim.is_final_sale is True:
        return GuardrailResult(
            triggered=True,
            action="AUTO_DENY",
            reasons=[
                "Item is marked Final Sale and is not eligible "
                "for return or exchange."
            ]
        )

    #Guardrail 5: 50%+ Discount exclusion
    if(
        claim.discount_percentage is not None
        and claim.discount_percentage >= 50
    ):
        return GuardrailResult(
            triggered=True,
            action="AUTO_DENY",
            reasons=[
                "Item was purchased at a discount of 50% or more "
                "and is not eligible for return or exchange."
            ]
        )

    #Guardrail 6: Shipping damagen requires photo
    if claim_type == "shipping_damage":
        if not claim.has_photo_evidence:
            reasons.append(
                "Shipping damage claim requires photo evidence."
            )

    #Guardrail 7: High-value defect requires photo
    if (
        claim_type == "manufacturing_defect"
        and claim.item_value_usd >= WARRANTY_PHOTO_THRESHOLD
        and not claim.has_photo_evidence
    ):
        reasons.append(
            "Defect claim of $75 or more requires photo evidence."
        )

    if reasons:
        return GuardrailResult(
            triggered=True,
            action="HUMAN_REVIEW",
            reasons=reasons
        )

    return GuardrailResult(
        triggered=False,
        action=None,
        reasons=[]
    )
