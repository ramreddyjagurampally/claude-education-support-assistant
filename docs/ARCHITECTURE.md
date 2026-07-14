# Architecture

1. User uploads an approved document.
2. The app extracts text and creates overlapping passages.
3. TF-IDF retrieval ranks passages against the user's question.
4. The safety layer checks several obvious unsafe request patterns.
5. The relevant passages and question are sent to Claude.
6. Claude must cite source IDs or admit that the sources are insufficient.
7. Anonymous usage metadata and optional feedback are stored in local CSV files.

## Why TF-IDF

It is inexpensive, transparent, easy to maintain, and appropriate for a small prototype.

## Limitations

- Weaker semantic retrieval than embeddings
- Scanned PDFs may need OCR
- Rule-based safety checks are incomplete
- CSV logs and file uploads are not production infrastructure
- Model output still requires human review
