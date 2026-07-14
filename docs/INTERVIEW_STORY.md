# Interview Story Framework

## Situation
Education and community organizations often have policy and support information spread across documents. Users need clear answers, but a generic chatbot can fabricate policies.

## Task
Build a low-cost prototype that answers only from approved materials, exposes evidence, admits uncertainty, and can be handed to another owner.

## Actions
- Defined scope and non-goals.
- Built local document extraction, chunking, and TF-IDF retrieval.
- Sent only retrieved passages to Claude.
- Required citations and an explicit insufficient-evidence response.
- Added basic prompt-injection, high-stakes, and academic-integrity boundaries.
- Created unit tests, evaluation cases, feedback capture, training, runbook, and handoff documents.

## Results
Replace this section with actual results after running the project:
- Evaluation pass rate
- Number of user tests
- One observed failure
- One improvement
- One remaining limitation

## What I would do differently
Use approved document versioning, embeddings with reranking, stronger privacy controls, authentication, production observability, and a formal human-escalation workflow.
