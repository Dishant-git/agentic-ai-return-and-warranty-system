from app.models.schemas import Claim, TriageResponse
from app.rag.retriever import PolicyRetriever
from app.agent.claim_agent import ClaimAgent
from app.guardrails.rules import apply_guardrails
from app.agent.claim_agent import ClaimAgent
from app.guardrails.claim_guardrails import ClaimGuardrails
from app.rag.retriever import PolicyRetriever


class ClaimService:

    def __init__(self):
        self.retriever = PolicyRetriever()
        self.agent = ClaimAgent()
        self.auto_approval_threshold = 0.85
        self.guardrails = ClaimGuardrails()

    def triage_claim(
        self,
        claim: Claim
    ) -> TriageResponse:

        # Step 1: RAG retrieval
        policies = self.retriever.retrieve(
            claim.claim_text
        )

        # Step 2: AI analysis
        recommendation = self.agent.analyze(
            claim,
            policies
        )

        # Step 3: Deterministic guardrails
        guardrail_result = self.guardrails.evaluate(
            claim,
            recommendation,
            policies
        )

        # Guardrails override AI
        if guardrail_result.triggered:
            return TriageResponse(
                claim_id=claim.id,
                claim_type=recommendation.claim_type,
                final_decision=guardrail_result.action,
                confidence=recommendation.confidence,
                reasoning=recommendation.reasoning,
                policy_ids=recommendation.policy_ids,
                guardrail_triggered=True,
                guardrail_reasons=guardrail_result.reasons,
                next_action="Route claim to human review queue"
                if guardrail_result.action == "HUMAN_REVIEW"
                else "Mark claim as denied"
            )

        # Step 4: Low-confidence check
        if recommendation.confidence < self.auto_approval_threshold:

            return TriageResponse(
                claim_id=claim.id,
                claim_type=recommendation.claim_type,
                final_decision="HUMAN_REVIEW",
                confidence=recommendation.confidence,
                reasoning=recommendation.reasoning,
                policy_ids=recommendation.policy_ids,
                guardrail_triggered=False,
                guardrail_reasons=[
                    "AI confidence below auto-approval threshold."
                ],
                next_action="Route claim to human review queue"
            )

        # Step 5: Safe AI decision
        return TriageResponse(
            claim_id=claim.id,
            claim_type=recommendation.claim_type,
            final_decision=recommendation.recommended_action,
            confidence=recommendation.confidence,
            reasoning=recommendation.reasoning,
            policy_ids=recommendation.policy_ids,
            guardrail_triggered=False,
            guardrail_reasons=[],
            next_action=self.get_next_action(
                recommendation.recommended_action
            )
        )

    def get_next_action(self, decision: str):
        actions = {
            "AUTO_APPROVE":
                "Call backend Claims API to approve and initiate resolution",

            "AUTO_DENY":
                "Update claim status to denied and provide policy reason",

            "HUMAN_REVIEW":
                "Add claim to returns team review queue"
        }

        return actions.get(
            decision,
            "Add claim to human review queue"
        )

    def process_claim(self, claim: Claim):
        # Step 1: Retrieve relevant policies
        policies = self.retriever.retrieve(
            claim.claim_text,
            top_k=3
        )

        # Step 2: Ask Gemini for a recommendation
        recommendation = self.agent.analyze(
            claim,
            policies
        )

        # Step 3: Apply deterministic guardrails
        guardrail_result = self.guardrails.evaluate(
            claim,
            recommendation
        )

        # Step 4: Build final response
        return {
            "claim_id": claim.id,

            "retrieved_policies": [
                {
                    "id": policy.id,
                    "title": policy.title,
                    "similarity_score": policy.similarity_score
                }
                for policy in policies
            ],

            "agent_recommendation": recommendation.model_dump(),

            "final_action": guardrail_result["final_action"],

            "guardrail_triggered": guardrail_result[
                "guardrail_triggered"
            ],

            "guardrail_flags": guardrail_result["flags"]
        }