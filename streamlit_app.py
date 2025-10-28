import streamlit as st
import pandas as pd
from qa_system import QASystem

st.set_page_config(page_title="Project Samarth", layout="wide")

@st.cache_resource
def load_model():
    qa = QASystem(
        "data/All-India_-Crop-wise-Area,-Production-&-Yield.csv",
        "data/Sub_Division_IMD_2017.csv"
    )
    qa.build()
    return qa

st.title("🌾 Project Samarth — Intelligent Data Q&A System")
st.caption("Ask complex questions about India's agricultural production and rainfall trends.")

qa = load_model()

query = st.text_input("Ask your question here 👇")

if st.button("Get Answer") and query.strip():
    with st.spinner("Analyzing data..."):
        result = qa.answer(query)

    # Handle correlation questions (with plot)
    if "plot" in result and result["plot"]:
        st.success(result["answer"])
        st.image(result["plot"], caption="Rainfall vs Crop Production Correlation")
        st.dataframe(pd.DataFrame(result["data"]))
    elif result.get("method") == "structured":
        st.success(result["answer"])
        st.dataframe(pd.DataFrame(result["source"]))
    elif result.get("method") == "retrieval":
        st.info(result["answer"])
        for i, r in enumerate(result["source"]):
            with st.expander(f"Result {i+1} ({r['type']}, score={r['score']:.3f})"):
                st.json(r["row"])
    else:
        st.warning(result.get("answer", "Sorry, I couldn't find relevant data."))
