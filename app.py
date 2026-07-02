import streamlit as st
import json
import pandas as pd
from evidencerank.ranker import EvidenceRanker

st.set_page_config(page_title="EvidenceRank", layout="wide", page_icon="🤖")

st.title("🤖 EvidenceRank Dashboard")
st.markdown("""
**Job:** Senior AI Engineer - Founding Team at Redrob AI.  
**Target:** 5-9 YOE, production vector search experience, product company background, strong availability signals.
""")

def load_default_data():
    try:
        with open("results/top_candidates.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def process_jsonl(file_obj):
    candidates = []
    for line in file_obj:
        if line.strip():
            candidates.append(json.loads(line))
    
    ranker = EvidenceRanker()
    scored = [ranker.score_candidate(c) for c in candidates]
    scored.sort(key=lambda x: x["score"], reverse=True)
    for i, res in enumerate(scored):
        res["rank"] = i + 1
    return scored[:25]

data = load_default_data()

uploaded_file = st.sidebar.file_uploader("Upload candidates JSONL", type=["jsonl"])

if uploaded_file is not None:
    data = process_jsonl(uploaded_file)
    st.sidebar.success("Successfully ranked uploaded candidates.")
elif data is None:
    st.warning("No pre-generated results found. Please upload a JSONL file or run `rank.py` first.")

if data:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Top Candidates")
        df = pd.DataFrame(data)
        # Select columns for table
        display_df = df[['rank', 'name', 'score', 'title']]
        
        # We can use st.dataframe with selection in newer streamlit versions, 
        # but to be safe and compatible, we'll use a selectbox or radio.
        selected_name = st.selectbox("Select Candidate to view details:", display_df['name'].tolist())
        st.dataframe(display_df.set_index('rank'), use_container_width=True)
        
    with col2:
        selected_cand = next((c for c in data if c['name'] == selected_name), None)
        if selected_cand:
            st.subheader(f"{selected_cand['name']} - Score: {selected_cand['score']}")
            st.markdown(f"**{selected_cand['title']}** | 📍 {selected_cand['location']}")
            
            st.markdown("### 📊 Score Breakdown")
            breakdown = selected_cand['score_breakdown']
            bd_df = pd.DataFrame(list(breakdown.items()), columns=['Component', 'Score'])
            st.bar_chart(bd_df.set_index('Component'))
            
            st.markdown("### ✅ Positives")
            if selected_cand['positives']:
                for p in selected_cand['positives']:
                    st.success(p)
            else:
                st.info("No standout positives found.")
                
            st.markdown("### ⚠️ Concerns")
            if selected_cand['concerns']:
                for c in selected_cand['concerns']:
                    st.error(c)
            else:
                st.info("No major concerns found.")
                
            st.markdown("### 🎤 Interview Probe")
            st.info(selected_cand['interview_question'])
            
            st.markdown("### 🤖 Reasoning Summary")
            st.write(selected_cand['reasoning'])
