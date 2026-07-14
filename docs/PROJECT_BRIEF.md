# Project Brief

## Problem

Small education and community organizations often keep important support information across handbooks, FAQs, and policy documents. Students struggle to locate trustworthy answers, while staff repeatedly answer routine questions. A generic chatbot can increase risk by inventing organizational policies.

## Target users

- Students seeking clear support information
- Staff answering recurring questions
- A future owner responsible for documents, testing, and support

## In scope

- Approved PDF, TXT, and Markdown documents
- Local passage retrieval
- Claude-generated answers grounded in retrieved passages
- Citations and explicit uncertainty
- Lightweight safety checks
- Anonymous usage and feedback logging
- Evaluation, training, operations, and handoff materials

## Out of scope

- Protected student records
- Automated eligibility, disciplinary, or enrollment decisions
- Professional legal, medical, immigration, or financial advice
- Production identity and access management

## Four-sprint plan

1. Discovery: interview users, identify repeated questions, inventory authoritative documents.
2. Prototype: build ingestion, retrieval, Claude response generation, citations, and UI.
3. Evaluation: test grounding, unsupported questions, prompt injection, and usability.
4. Enablement: train users, pair with the owner, run a failure exercise, and complete handoff.
