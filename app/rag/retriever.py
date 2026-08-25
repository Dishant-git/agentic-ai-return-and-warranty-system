import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.schemas import RetrievedPolicy


BASE_DIR = Path(__file__).resolve().parents[1]
POLICY_FILE = BASE_DIR / "data" / "return_policy_kb.json"


class PolicyRetriever:

    def __init__(self):

        with open(POLICY_FILE, "r") as file:
            self.policies = json.load(file)

        self.documents = [
            f"{policy['title']} {policy['category']} {policy['policy_text']}"
            for policy in self.policies
        ]

        self.vectorizer = TfidfVectorizer(stop_words="english")

        self.document_vectors = self.vectorizer.fit_transform(
            self.documents
        )

    def retrieve(self, claim_text: str, top_k: int = 3):

        claim_vector = self.vectorizer.transform([claim_text])

        scores = cosine_similarity(
            claim_vector,
            self.document_vectors
        )[0]

        ranked_indexes = scores.argsort()[::-1][:top_k]

        results = []

        for index in ranked_indexes:

            policy = self.policies[index]

            results.append(
                RetrievedPolicy(
                    id=policy["id"],
                    title=policy["title"],
                    policy_text=policy["policy_text"],
                    confidence_tag=policy["confidence_tag"],
                    similarity_score=round(float(scores[index]), 4)
                )
            )

        return results