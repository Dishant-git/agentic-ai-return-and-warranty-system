import json
from pathlib import Path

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

    with open(
        CLAIMS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        claims_data = json.load(file)

    claim_service = ClaimService()

    print("\n" + "=" * 100)
    print("NORTHWIND RETURNS & WARRANTY AGENT - FULL PIPELINE TEST")
    print("=" * 100)

    for claim_data in claims_data:

        claim = Claim(
            id=claim_data["id"],
            customer_id=claim_data["customer_id"],
            item_value_usd=claim_data["item_value_usd"],
            days_since_delivery=claim_data[
                "days_since_delivery"
            ],
            prior_claims_90d=claim_data[
                "prior_claims_90d"
            ],
            claim_text=claim_data["claim_text"]
        )

        result = claim_service.process_claim(claim)

        print("\n" + "-" * 100)
        print(f"Claim ID: {claim.id}")
        print(f"Expected Type: {claim_data['expected_type']}")

        print("\nAgent Recommendation:")
        print(
            result["agent_recommendation"][
                "recommended_action"
            ]
        )

        print(
            "Confidence:",
            result["agent_recommendation"][
                "confidence"
            ]
        )

        print(
            "Final Action:",
            result["final_action"]
        )

        if result["guardrail_triggered"]:

            print(
                "Guardrail Flags:",
                result["guardrail_flags"]
            )

        else:

            print("Guardrail Flags: None")

    print("\n" + "=" * 100)
    print("FULL PIPELINE TEST COMPLETE")
    print("=" * 100)


if __name__ == "__main__":
    main()