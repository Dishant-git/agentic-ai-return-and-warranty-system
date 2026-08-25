# Returns & Warranty Claim Triage Agent

An Agentic AI POC for automatically triaging customer return and warranty claims for an e-commerce company.

## Business Problem

Northwind Outdoor Gear receives approximately 200 return and warranty claims every week through a free-text web form.

Currently, both simple and complicated claims enter the same queue and are manually reviewed by the returns team. This creates unnecessary delays for routine claims while consuming human effort that could be spent on complex cases.

The goal of this POC is to determine whether an AI agent can:

- Understand customer claim descriptions
- Retrieve relevant return/warranty policies
- Classify claims
- Automatically approve safe, routine claims
- Deny claims that clearly violate policy
- Escalate risky or ambiguous claims to a human
- Enforce business guardrails before any final action

---

## Solution Overview

The system follows a **RAG + LLM + deterministic Guardrails + Human-in-the-Loop** architecture.

```text
Customer Claim
      |
      v
Claim API
      |
      v
Policy Retriever (RAG)
      |
      |---- Retrieve relevant policies
      v
Claim Analysis Agent
      |
      |---- Claim type
      |---- Recommended action
      |---- Confidence
      |---- Policy references
      v
Guardrail Engine
      |
      +---- High Value Item ---------> HUMAN REVIEW
      |
      +---- Repeat Claim Pattern ----> HUMAN REVIEW
      |
      +---- Low Confidence ----------> HUMAN REVIEW
      |
      +---- Safe Claim
                |
                v
        Final Decision
        /      |       \
       /       |        \
AUTO_APPROVE  DENY   HUMAN_REVIEW
