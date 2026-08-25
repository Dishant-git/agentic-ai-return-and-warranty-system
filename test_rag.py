import json
from app.rag.retriever import PolicyRetriever
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
# Path to sample claims
CLAIMS_FILE = BASE_DIR / "app" / "data" / "sample_claims.json"


def main():

    # Load sample claims
    with open(CLAIMS_FILE, "r") as file:
        claims = json.load(file)

    # Initialize RAG retriever
    retriever = PolicyRetriever()

    print("\n" + "=" * 100)
    print("NORTHWIND RETURNS & WARRANTY AGENT - RAG VALIDATION")
    print("=" * 100)

    for claim in claims:

        print("\n" + "-" * 100)
        print(f"Claim ID       : {claim['id']}")
        print(f"Expected Type  : {claim['expected_type']}")
        print(f"Claim          : {claim['claim_text']}")

        results = retriever.retrieve(
            claim["claim_text"],
            top_k=3
        )

        print("\nRetrieved Policies:")

        for rank, policy in enumerate(results, start=1):

            print(
                f"{rank}. "
                f"{policy.id} | "
                f"{policy.title} | "
                f"score={policy.similarity_score}"
            )

    print("\n" + "=" * 100)
    print("RAG VALIDATION COMPLETE")
    print("=" * 100)


if __name__ == "__main__":
    main()