# Operations Runbook

## Start

```powershell
streamlit run app.py
```

## Test

```powershell
pytest
python run_evals.py
```

## Common failures

### API key missing
Copy `.env.example` to `.env`, add the key, and restart.

### Unsupported or incorrect answer
Identify whether retrieval selected the wrong evidence, add the case to `evals/cases.jsonl`, correct the document, prompt, or retrieval behavior, and rerun all evaluations.

### PDF text missing
Confirm that the PDF contains selectable text. Scanned PDFs require OCR before upload.

## Incident response

1. Stop relying on the answer.
2. Escalate to the human owner.
3. Preserve only necessary non-sensitive diagnostics.
4. Add a regression evaluation.
5. Correct and retest before use.

Never commit `.env` or sensitive logs.
