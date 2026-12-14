
import streamlit as st

from Database.db_utils import query_df
from Database.exercise_management import (
    VALID_MUSCLES,
    add_exercise,
    delete_exercise,
    update_exercise,
)


# ================= RESULT MESSAGE =================

def _show(result):

    ok, msg = result

    if ok:
        st.success(msg)
    else:
        st.error(msg)

    return ok


# ================= MANAGE EXERCISES =================

def manage_exercises_page():

    st.title("🛠️ Manage Exercises")

    if not VALID_MUSCLES:
        st.error("No muscle groups are configured.")
        return

    # ================= ADD EXERCISE =================

    st.subheader("Add exercise")

    with st.form("add_exercise_form", clear_on_submit=True):

        name = st.text_input("Exercise name")

        muscle = st.selectbox(
            "Target muscle",
            VALID_MUSCLES
        )

        desc = st.text_area("Description")

        add_clicked = st.form_submit_button("Add")

    if add_clicked:

        if not name.strip():

            st.error("Exercise name is required.")

        else:

            result = add_exercise(
                name.strip(),
                muscle,
                desc.strip()
            )

            if _show(result):
                st.rerun()

    st.divider()

    # ================= LOAD EXERCISES =================

    st.subheader("Edit / Delete Exercise")

    try:

        df = query_df(
            """
            SELECT
                exercise_id,
                exercise_name,
                target_muscle,
                description

            FROM exercises

            ORDER BY target_muscle, exercise_name
            """
        )

    except Exception as exc:

        st.error("Could not load exercises.")
        st.exception(exc)
        return

    if df.empty:

        st.info("No exercises yet.")
        return

    # ================= SELECT EXERCISE =================

    labels = {
        int(row.exercise_id):
        f"{row.exercise_name} ({row.target_muscle})"

        for row in df.itertuples()
    }

    ex_id = st.selectbox(
        "Choose exercise",
        list(labels.keys()),
        format_func=lambda i: labels[i]
    )

    row = df[df["exercise_id"] == ex_id].iloc[0]

    # ================= EDIT EXERCISE =================

    with st.form(f"edit_exercise_form_{ex_id}"):

        new_name = st.text_input(
            "Exercise name",
            value=row["exercise_name"]
        )

        new_muscle = st.selectbox(
            "Target muscle",
            VALID_MUSCLES,
            index=(
                VALID_MUSCLES.index(row["target_muscle"])
                if row["target_muscle"] in VALID_MUSCLES
                else 0
            )
        )

        new_desc = st.text_area(
            "Description",
            value=row["description"] or ""
        )

        col1, col2 = st.columns(2)

        save = col1.form_submit_button("Save changes")

        remove = col2.form_submit_button("Delete exercise")

    # ================= SAVE CHANGES =================

    if save:

        if not new_name.strip():

            st.error("Exercise name is required.")

        else:

            result = update_exercise(
                ex_id,
                new_name.strip(),
                new_muscle,
                new_desc.strip()
            )

            if _show(result):
                st.rerun()

    # ================= DELETE EXERCISE =================

    if remove:

        result = delete_exercise(ex_id)

        if _show(result):
            st.rerun()
