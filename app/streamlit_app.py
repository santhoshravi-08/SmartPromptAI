import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Let "from src..." work when Streamlit runs this file directly.
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from src.database.history import PromptHistory
from src.optimization.improver import improve_prompt

DB_PATH = PROJECT_ROOT / "data" / "processed" / "smart_prompt.db"


def open_history():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return PromptHistory(str(DB_PATH))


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
        new_result = improve_prompt(prompt)

        history = open_history()
        try:
            history.save_result(new_result)
        finally:
            history.close()

        st.session_state["result"] = new_result

result = st.session_state.get("result")

if result:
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

# History panel (after saving, so a new entry shows immediately)
st.sidebar.header("History")

history = open_history()
try:
    entries = history.get_recent(10)

    if not entries:
        st.sidebar.caption("No saved prompts yet.")

    for entry in entries:
        preview = entry["original_prompt"]

        if len(preview) > 60:
            preview = preview[:57] + "..."

        st.sidebar.write(preview)
        st.sidebar.caption(
            f"{entry['category']} · "
            f"{entry['score_before']} → {entry['score_after']}"
        )

        if st.sidebar.button("Delete", key=f"delete_{entry['id']}"):
            history.delete_entry(entry["id"])
            st.rerun()
finally:
    history.close()