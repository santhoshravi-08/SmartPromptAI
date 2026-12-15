import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Let "from src..." work when Streamlit runs this file directly.
sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3

import streamlit as st

from src.database.history import PromptHistory
from src.database.session import is_valid_session_id, new_session_id
from src.optimization.improver import improve_prompt

DB_PATH = PROJECT_ROOT / "data" / "processed" / "smart_prompt.db"


def get_session_id():
    # The id lives in the page URL (?sid=...), so a reload or a
    # bookmark brings the same history back. It separates visitors;
    # it is not a login. Only well-formed ids are accepted from the URL.
    if "session_id" not in st.session_state:
        from_url = st.query_params.get("sid")

        if is_valid_session_id(from_url):
            st.session_state["session_id"] = from_url
        else:
            st.session_state["session_id"] = new_session_id()

    session_id = st.session_state["session_id"]

    if st.query_params.get("sid") != session_id:
        st.query_params["sid"] = session_id

    return session_id


def open_history():
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        return PromptHistory(str(DB_PATH), session_id=get_session_id())
    except (sqlite3.Error, OSError):
        st.error(
            "The history database could not be opened. "
            "Your data has not been changed. Close other programs "
            f"using it, or move or repair the file at {DB_PATH}, "
            "then reload the page."
        )
        st.stop()


st.set_page_config(page_title="SMART PROMPT AI", page_icon="✨")

st.title("SMART PROMPT AI")
st.write("Write a prompt and get a better version, a quality score and ideas.")
st.caption(
    "Bookmark this page to keep your history. "
    "Anyone with this link can see it, so don't share it."
)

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
        try:
            new_result = improve_prompt(prompt)
        except ValueError as error:
            st.error(str(error))
            st.stop()

        history = open_history()
        try:
            entry_id = history.save_result(new_result)
        finally:
            history.close()

        st.session_state["result"] = new_result
        st.session_state["entry_id"] = entry_id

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

    entry_id = st.session_state.get("entry_id")

    # Show the rating buttons only while the entry is still saved.
    if entry_id is not None:
        history = open_history()
        try:
            entry_still_saved = history.entry_exists(entry_id)
        finally:
            history.close()

        if not entry_still_saved:
            entry_id = None

    if entry_id is not None:
        st.write("Was this helpful?")
        col_up, col_down, _ = st.columns([1, 1, 6])

        rating = None

        if col_up.button("👍", key="rate_up"):
            rating = 1

        if col_down.button("👎", key="rate_down"):
            rating = 0

        history = open_history()
        try:
            if rating is not None:
                history.save_feedback(entry_id, rating)

            saved_rating = history.get_feedback(entry_id)
        finally:
            history.close()

        if saved_rating == 1:
            st.caption("You rated this helpful.")
        elif saved_rating == 0:
            st.caption("You rated this not helpful.")

        history = open_history()
        try:
            if history.is_saved(entry_id):
                if st.button("Saved - click to remove", key="toggle_save"):
                    history.unsave_prompt(entry_id)
                    st.rerun()
            elif st.button("Save this prompt", key="toggle_save"):
                history.save_prompt(entry_id)
                st.rerun()
        finally:
            history.close()

    if result["suggestions"]:
        st.subheader("Still worth adding")
        for item in result["suggestions"]:
            st.write(f"- {item['suggestion']}")

    st.subheader("Recommended templates")
    for item in result["recommended_templates"]:
        st.write(f"**{item['category']}**")
        st.code(item["template"], language=None)

# Saved panel (prompts the user chose to keep)
st.sidebar.header("Saved")

history = open_history()
try:
    saved_entries = history.get_saved(10)

    if not saved_entries:
        st.sidebar.caption("Nothing saved yet.")

    for saved in saved_entries:
        label = saved["original_prompt"]

        if len(label) > 40:
            label = label[:37] + "..."

        with st.sidebar.expander(label):
            st.code(saved["optimized_prompt"], language=None)
            st.caption(
                f"{saved['category']} - "
                f"{saved['score_before']} to {saved['score_after']}"
            )

            if st.button("Unsave", key=f"unsave_{saved['id']}"):
                history.unsave_prompt(saved["id"])
                st.rerun()
finally:
    history.close()

# History panel (after saving, so a new entry shows immediately)
st.sidebar.header("History")

history = open_history()
try:
    entries = history.get_recent(10)

    if not entries:
                st.sidebar.caption("No history yet.")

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

            # Hide the rating buttons if their entry was just deleted.
            if st.session_state.get("entry_id") == entry["id"]:
                st.session_state["entry_id"] = None
            st.rerun()
finally:
    history.close()