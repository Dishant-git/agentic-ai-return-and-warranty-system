from fastapi import FastAPI
from app.rag.retriever import PolicyRetriever
from app.models.schemas import Claim, TriageResponse
from app.services.claim_service import ClaimService


app = FastAPI(
    title="Northwind Returns & Warranty Claim Triage Agent",
    version="0.1.0"
)


claim_service = ClaimService()
policy_retriever = PolicyRetriever()

@app.post("/claims/retrieve-policy")
def retrieve_policy(claim: Claim):

    policies = policy_retriever.retrieve(
        claim.claim_text,
        top_k=3
    )

    return {
        "claim_id": claim.id,
        "retrieved_policies": [
            {
                "id": policy.id,
                "title": policy.title,
                "policy_text": policy.policy_text,
                "similarity_score": policy.similarity_score
            }
            for policy in policies
        ]
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


@app.post(
    "/claims/triage",
    response_model=TriageResponse
)
def triage_claim(
    claim: Claim
):

    return claim_service.triage_claim(claim)