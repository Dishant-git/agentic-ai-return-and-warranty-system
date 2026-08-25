import json
from pathlib import Path
from time import sleep

from app.models.schemas import Claim
from app.services.claim_service import ClaimService


BASE_DIR = Path(__file__).resolve().parent

CLAIMS_FILE = (
    BASE_DIR
    / "app"
    / "data"
    / "sample_claims.json"
)


def main():

    with open(CLAIMS_FILE, "r", encoding="utf-8") as file:
        claims_data = json.load(file)

    claim_service = ClaimService()

    # Only claim-07 and claim-08
    remaining_claims = claims_data[6:]

    print("\n" + "=" * 100)
    print("TESTING REMAINING CLAIMS")
    print("=" * 100)

    for index, claim_data in enumerate(remaining_claims):

        claim = Claim(
            id=claim_data["id"],
            customer_id=claim_data["customer_id"],
            item_value_usd=claim_data["item_value_usd"],
            days_since_delivery=claim_data["days_since_delivery"],
            prior_claims_90d=claim_data["prior_claims_90d"],
            claim_text=claim_data["claim_text"]
        )

        result = claim_service.process_claim(claim)

        print("\n" + "-" * 100)
        print(f"Claim ID: {claim.id}")
        print(f"Expected Type: {claim_data['expected_type']}")

        print(
            "Agent Recommendation:",
            result["agent_recommendation"]["recommended_action"]
        )

        print(
            "Confidence:",
            result["agent_recommendation"]["confidence"]
        )

        print(
            "Final Action:",
            result["final_action"]
        )

        print(
            "Guardrail Flags:",
            result["guardrail_flags"] or "None"
        )

        # Prevent rapid consecutive Gemini calls
        if index < len(remaining_claims) - 1:
            print("\nWaiting 15 seconds before next claim...")
            sleep(15)

    print("\n" + "=" * 100)
    print("REMAINING CLAIMS TEST COMPLETE")
    print("=" * 100)


if __name__ == "__main__":
    main()