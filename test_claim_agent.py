import json
from pathlib import Path

from app.agent.claim_agent import ClaimAgent
from app.models.schemas import Claim
from app.rag.retriever import PolicyRetriever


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

        claims = json.load(file)

    claim_data = claims[0]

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

    retriever = PolicyRetriever()
    agent = ClaimAgent()

    policies = retriever.retrieve(
        claim.claim_text,
        top_k=3
    )

    recommendation = agent.analyze(
        claim,
        policies
    )

    print("\n" + "=" * 80)
    print("CLAIM AGENT TEST")
    print("=" * 80)

    print(f"\nClaim ID: {claim.id}")

    print("\nRetrieved Policies:")

    for policy in policies:
        print(
            f"- {policy.id}: {policy.title}"
        )

    print("\nAgent Recommendation:")
    print(
        json.dumps(
            recommendation.model_dump(),
            indent=2
        )
    )

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
    