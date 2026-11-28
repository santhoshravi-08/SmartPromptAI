import sys
from pathlib import Path

# Let "from src..." work when Streamlit runs this file directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from src.optimization.improver import improve_prompt

st.set_page_config(page_title="SMART PROMPT AI", page_icon="✨")

st.title("SMART PROMPT AI")
st.write("Write a prompt and get a better version, a quality score and ideas.")

prompt = st.text_area(
    "Your prompt",
    height=150,
    max_chars=10000,
    placeholder="Example: Explain photosynthesis to me",
)

if st.button("Improve prompt", type="primary"):

    if not prompt.strip():
        st.warning("Please type a prompt first.")
    else:
        result = improve_prompt(prompt)
        evaluation = result["evaluation"]

        st.subheader("Quality score")
        col_before, col_after = st.columns(2)
        col_before.metric("Before", evaluation["before"]["overall_score"])
        col_after.metric(
            "After",
            evaluation["after"]["overall_score"],
            delta=evaluation["score_change"],
        )

        st.caption(f"Detected category: {result['category']}")

        st.subheader("Improved prompt")
        st.code(result["optimization"]["optimized_prompt"], language=None)

        if result["suggestions"]:
            st.subheader("Still worth adding")
            for item in result["suggestions"]:
                st.write(f"- {item['suggestion']}")

        st.subheader("Recommended templates")
        for item in result["recommended_templates"]:
            st.write(f"**{item['category']}**")
            st.code(item["template"], language=None)