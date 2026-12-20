
import pandas as pd
import streamlit as st

from Database.db_utils import query_df


# ================= REPORT 1 =================

def get_goal_report():
    """Count fitness profiles by fitness goal."""

    return query_df(
        """
        SELECT
            COALESCE(
                NULLIF(TRIM(fitness_goal), ''),
                'Not specified'
            ) AS goal,
            COUNT(*) AS profile_count

        FROM fitness_profiles

        GROUP BY goal

        ORDER BY profile_count DESC
        """
    )


# ================= REPORT 2 =================

def get_training_days_report():
    """Count workout plans by weekly training days."""

    df = query_df(
        """
        SELECT
            training_days,
            COUNT(*) AS plan_count

        FROM workout_plans

        WHERE training_days BETWEEN 1 AND 6

        GROUP BY training_days

        ORDER BY training_days
        """
    )

    all_days = pd.DataFrame({
        "training_days": [1, 2, 3, 4, 5, 6]
    })

    if df.empty:
        return all_days.assign(plan_count=0)

    df = all_days.merge(
        df,
        on="training_days",
        how="left"
    )

    df["plan_count"] = df["plan_count"].fillna(0).astype(int)

    return df


# ================= REPORTS PAGE =================

def reports_page():

    st.title("📊 Reports & Statistics")

    st.caption(
        "These reports are calculated from the central SQLite database."
    )

    try:

        # Get report data
        goals = get_goal_report()
        days = get_training_days_report()

        # ================= GOALS REPORT =================

        st.subheader("Report 1 — Fitness Profiles by Goal")

        if goals.empty:

            st.info("No profile data is available yet.")

        else:

            left, right = st.columns([3, 2])

            with left:

                st.bar_chart(
                    goals.set_index("goal")["profile_count"]
                )

            with right:

                st.dataframe(
                    goals,
                    use_container_width=True,
                    hide_index=True
                )

                st.metric(
                    "Profiles counted",
                    int(goals["profile_count"].sum())
                )

        st.divider()

        # ================= TRAINING DAYS REPORT =================

        st.subheader("Report 2 — Workout Plans by Weekly Training Days")

        left, right = st.columns([3, 2])

        with left:

            chart_df = days.copy()

            chart_df["training_days"] = (
                chart_df["training_days"].astype(str) + " days"
            )

            st.bar_chart(
                chart_df.set_index("training_days")["plan_count"]
            )

        with right:

            display_df = days.rename(
                columns={
                    "training_days": "Training days / week",
                    "plan_count": "Number of plans"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Plans counted",
                int(days["plan_count"].sum())
            )

        st.divider()

        # ================= DOWNLOAD REPORTS =================

        d1, d2 = st.columns(2)

        d1.download_button(
            "Download goals report (CSV)",
            goals.to_csv(index=False).encode("utf-8"),
            file_name="fitness_profiles_by_goal.csv",
            mime="text/csv",
            use_container_width=True
        )

        d2.download_button(
            "Download training-days report (CSV)",
            days.to_csv(index=False).encode("utf-8"),
            file_name="workout_plans_by_training_days.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.caption(
            "Reports show database statistics only."
        )

    except Exception as exc:

        st.error("Could not generate reports.")
        st.exception(exc)
