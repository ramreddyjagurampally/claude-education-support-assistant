from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from src.assistant import ask_claude
from src.document_store import build_chunks, extract_text, retrieve
from src.logging_utils import append_csv, query_id
from src.safety import check_query


load_dotenv()
st.set_page_config(page_title="Claude Education Support Assistant", page_icon="🎓")
st.title("Claude Education Support Assistant")
st.caption("Grounded answers from approved documents, with citations and clear uncertainty.")

with st.sidebar:
    mode = st.selectbox("Response mode", ["Student support", "Staff support", "Plain-language rewrite"])
    top_k = st.slider("Passages to retrieve", 2, 6, 4)
    model = st.text_input("Claude model", os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5"))
    st.info("Do not upload confidential or personally identifiable information.")

uploads = st.file_uploader(
    "Upload approved PDF, TXT, or Markdown documents",
    type=["pdf", "txt", "md"],
    accept_multiple_files=True,
)

documents = []
for uploaded in uploads or []:
    try:
        documents.append((uploaded.name, extract_text(uploaded.name, uploaded.getvalue())))
    except Exception as exc:
        st.warning(f"{uploaded.name}: {exc}")

chunks = build_chunks(documents)
if chunks:
    st.success(f"Indexed {len(chunks)} passages from {len(documents)} document(s).")
else:
    st.info("Upload documents or use the fictional examples in sample_data/.")

question = st.text_area("Ask a question", placeholder="When are tutoring sessions available?")

if st.button("Generate grounded answer", type="primary", disabled=not question.strip()):
    safety = check_query(question)
    qid = query_id(question)

    if not safety.allowed:
        answer = safety.message
        sources = []
        result = safety.category
    elif not chunks:
        answer = "I do not know based on the provided sources."
        sources = []
        result = "no_documents"
    else:
        sources = retrieve(question, chunks, top_k)
        try:
            response = ask_claude(question, sources, mode, model)
            answer = response.text
            result = "answered"
            append_csv("usage_log.csv", {
                "query_id": qid,
                "mode": mode,
                "model": response.model,
                "result": result,
                "retrieved_chunks": len(sources),
                "latency_seconds": round(response.latency_seconds, 3),
                "input_tokens": response.input_tokens or "",
                "output_tokens": response.output_tokens or "",
            })
        except Exception as exc:
            answer = f"The assistant could not complete the request: {exc}"
            result = "error"

    st.session_state["last_result"] = {
        "query_id": qid, "answer": answer, "sources": sources, "result": result
    }

result = st.session_state.get("last_result")
if result:
    st.subheader("Answer")
    st.markdown(result["answer"])

    if result["sources"]:
        with st.expander("Retrieved evidence"):
            for source in result["sources"]:
                st.markdown(f"**[{source.source_id}] {source.filename}**")
                st.write(source.text)

    rating = st.radio("Was this useful?", ["Yes", "Partly", "No"], horizontal=True)
    comment = st.text_input("Optional feedback")
    if st.button("Save feedback"):
        append_csv("feedback.csv", {
            "query_id": result["query_id"],
            "rating": rating,
            "comment": comment.strip(),
            "answer_result": result["result"],
        })
        st.success("Feedback saved locally.")

st.divider()
st.caption("Human review is required for consequential decisions. Raw questions are not stored.")
