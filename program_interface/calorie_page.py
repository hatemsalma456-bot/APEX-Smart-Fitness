
import streamlit as st

from program_interface.calorie_calculator import render_calorie_summary


st.title("Calorie Summary")

st.caption(
    "Your profile-based energy estimate."
)

user_id = st.session_state.get("user_id")

if user_id is None:
    st.error("Please login first.")
    st.stop()

render_calorie_summary(user_id)
