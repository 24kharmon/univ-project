import math
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="BYU Weekly Time & Service Planner",
    page_icon="⏱️",
    layout="wide",
)

# --- Default Week Values ---
DEFAULTS = {
    "credits": 15,
    "study_ratio": 2.0,
    "work_hours": 12,
    "sleep_per_night": 8.0,
    "meals_tasks_hours": 10,
    "commute_hours": 2,
    "exercise_hours": 5,
    "church_hours": 5,
    "service_hours": 2.0,
    "service_idx": 0,
    "has_exam": False,
}

# --- Service Ideas Pool ---
SERVICE_IDEAS = [
    "Invite a classmate sitting or studying alone to review notes together.",
    "Write a quick thank-you text or note to a roommate, TA, or professor.",
    "Spend 1 hour helping a roommate or neighbor clean up or run an errand.",
    "Check in on a friend who has been stressed about midterms or labs.",
    "Volunteer 1 hour at a campus, ward, or local Provo community service activity.",
    "Share a clean set of study notes or flashcards with your study group.",
]

# --- Session State Initialization ---
for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val


def reset_to_default_week():
    for key, val in DEFAULTS.items():
        st.session_state[key] = val


def next_service_idea():
    st.session_state.service_idx = (st.session_state.service_idx + 1) % len(SERVICE_IDEAS)


def add_service_hour():
    st.session_state.service_hours = min(15.0, st.session_state.service_hours + 1.0)


# --- Header ---
st.markdown(
    "<h1 style='text-align: center;'>Weekly Time & Purpose Planner</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align: center; color: gray;'>"
    "Design a balanced 168-hour BYU week that protects deep study, rest, and margin to serve others."
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

# --- Main Two-Column Layout ---
left_col, right_col = st.columns([1, 1.35], gap="large")

with left_col:
    header_col, reset_col = st.columns([1.6, 1])
    with header_col:
        st.subheader("Build Your Typical Week")
    with reset_col:
        st.button("↺ Reset Week", on_click=reset_to_default_week, width="stretch")

    credits = st.slider("Credit Hours", min_value=1, max_value=21, step=1, key="credits")
    study_ratio = st.slider(
        "Outside Study Hours Per Credit (hrs/wk)",
        min_value=0.5,
        max_value=3.5,
        step=0.5,
        key="study_ratio",
        help="Standard university guideline is ~2 hours of outside study per credit hour.",
    )
    work_hours = st.slider("Work / Internship Hours", min_value=0, max_value=40, step=1, key="work_hours")
    sleep_per_night = st.slider("Sleep (hrs/night)", min_value=4.0, max_value=10.0, step=0.5, key="sleep_per_night")
    meals_tasks_hours = st.slider(
        "Meals & Daily Tasks (hrs/wk)",
        min_value=3,
        max_value=15,
        step=1,
        key="meals_tasks_hours",
    )
    commute_hours = st.slider(
        "Commute & Walking to Class (hrs/wk)",
        min_value=0,
        max_value=15,
        step=1,
        key="commute_hours",
    )
    exercise_hours = st.slider(
        "Exercise & Physical Health (hrs/wk)",
        min_value=0,
        max_value=15,
        step=1,
        key="exercise_hours",
    )
    church_hours = st.slider(
        "Church & Gospel Study (hrs/wk)",
        min_value=0,
        max_value=15,
        step=1,
        key="church_hours",
    )
    service_hours = st.slider(
        "Intentional Service & Helping Others (hrs/wk)",
        min_value=0.0,
        max_value=15.0,
        step=0.5,
        key="service_hours",
    )

    # --- 1-Click Service Prompt Card (Above Exam Toggle) ---
    st.divider()
    with st.container(border=True):
        st.markdown("**Serve Others This Week**")
        st.info(f"💡 {SERVICE_IDEAS[st.session_state.service_idx]}")
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            st.button("🔄 New Service Idea", on_click=next_service_idea, width="stretch")
        with btn_col2:
            st.button("➕ Add 1 Hr to Service Budget", on_click=add_service_hour, width="stretch")

    st.divider()
    has_exam = st.toggle("Exam This Week?", key="has_exam")

    if has_exam:
        with st.container(border=True):
            st.markdown("**Exam Prep Details**")
            exam_name = st.text_input("Course / Exam Name", value="STAT / CS Midterm")
            days_until_exam = st.slider("Days Until Exam", min_value=2, max_value=10, value=5, step=1)
            total_topics = st.number_input(
                "Chapters or Topics to Cover",
                min_value=1,
                max_value=30,
                value=6,
                step=1,
                format="%d",
            )
            exam_prep_hours = st.slider(
                "Extra Exam Prep Hours This Week",
                min_value=1.0,
                max_value=25.0,
                value=6.0,
                step=0.5,
                help="Additional focused review hours on top of your normal weekly study.",
            )
    else:
        exam_name = ""
        days_until_exam = 5
        total_topics = 6
        exam_prep_hours = 0.0

# --- Weekly Calculations (168 Total Hours) ---
TOTAL_WEEK_HOURS = 168.0
class_hours = float(credits)
study_hours = round(credits * study_ratio, 1)
sleep_hours = round(sleep_per_night * 7, 1)
exam_hours = float(exam_prep_hours) if has_exam else 0.0

allocated_hours = round(
    class_hours
    + study_hours
    + exam_hours
    + float(work_hours)
    + sleep_hours
    + float(meals_tasks_hours)
    + float(commute_hours)
    + float(exercise_hours)
    + float(church_hours)
    + float(service_hours),
    1,
)
open_margin = round(TOTAL_WEEK_HOURS - allocated_hours, 1)

with right_col:
    st.subheader("Your 168-Hour Reality Check")

    # Top Summary Metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Allocated Hours", f"{allocated_hours:.1f} / 168 hrs")
    m2.metric(
        "Academics (Class + Study)",
        f"{class_hours + study_hours + exam_hours:.1f} hrs",
        delta=f"+{exam_hours:.1f} exam prep" if has_exam else None,
    )
    m3.metric(
        "Open Margin & Recharge",
        f"{open_margin:.1f} hrs",
        delta="Healthy buffer" if open_margin >= 8 else ("Tight week" if open_margin >= 0 else "Overbooked"),
        delta_color="normal" if open_margin >= 0 else "inverse",
    )

    # Status Callout
    if open_margin < 0:
        st.error(
            f"You are over-committed by **{abs(open_margin):.1f} hours** this week. "
            "Something will give—usually sleep or study quality—unless you trim a commitment."
        )
    elif open_margin < 8:
        st.warning(
            f"You have **{open_margin:.1f} hours** left for personal recharge and surprises. "
            "That leaves very little buffer when an unexpected assignment or opportunity to help a friend comes up."
        )
    else:
        st.success(
            f"You have **{open_margin:.1f} hours** of open margin for personal recharge, hobbies, and showing up "
            "reliably for people around you."
        )

    # Category Breakdown Bar Chart
    categories = [
        "Sleep",
        "Outside Study",
        "In-Class",
        "Work / Internship",
        "Meals & Daily Tasks",
        "Commute",
        "Exercise",
        "Church & Gospel Study",
        "Service",
        "Open Margin & Recharge",
    ]
    hours_list = [
        sleep_hours,
        study_hours,
        class_hours,
        float(work_hours),
        float(meals_tasks_hours),
        float(commute_hours),
        float(exercise_hours),
        float(church_hours),
        float(service_hours),
        max(0.0, open_margin),
    ]

    if has_exam:
        categories.insert(2, "Exam Prep")
        hours_list.insert(2, exam_hours)

    breakdown_df = pd.DataFrame({"Category": categories, "Hours": hours_list})

    st.bar_chart(
        breakdown_df,
        x="Category",
        y="Hours",
        horizontal=True,
        sort=False,
    )

    # Donut / Pie Chart with Slice Labels
    donut_df = breakdown_df[breakdown_df["Hours"] > 0].copy()
    total_shown = donut_df["Hours"].sum()
    if total_shown > 0:
        donut_df["Share"] = (donut_df["Hours"] / total_shown * 100).round(1)
        donut_df["Label"] = donut_df.apply(
            lambda r: f"{r['Hours']:.1f}h ({r['Share']:.0f}%)" if r["Share"] >= 5 else "",
            axis=1,
        )
    else:
        donut_df["Share"] = 0.0
        donut_df["Label"] = ""

    base_pie = alt.Chart(donut_df).encode(
        theta=alt.Theta("Hours:Q", stack=True),
        color=alt.Color("Category:N", title="Category", sort=None),
        tooltip=[
            alt.Tooltip("Category:N"),
            alt.Tooltip("Hours:Q", format=".1f"),
            alt.Tooltip("Share:Q", title="Share (%)", format=".1f"),
        ],
    )

    arcs = base_pie.mark_arc(innerRadius=55, outerRadius=105)
    slice_labels = base_pie.mark_text(radius=80, fill="white", fontSize=11, fontWeight="bold").encode(
        text=alt.Text("Label:N")
    )

    donut_chart = (arcs + slice_labels).properties(height=260)
    st.caption("Share of Your Week (labels shown on slices ≥ 5%)")
    st.altair_chart(donut_chart, width="stretch")

    # --- Contextual Exam Prep Game Plan ---
    exam_lines = []
    if has_exam:
        st.divider()
        with st.container(border=True):
            st.markdown(f"**Exam Prep Game Plan: {exam_name or 'Upcoming Exam'}**")
            daily_hours = round(exam_hours / days_until_exam, 1)
            learning_days = max(1, days_until_exam - 1)
            topics_per_day = math.ceil(total_topics / learning_days)

            e1, e2 = st.columns(2)
            e1.metric("Daily Exam Prep Target", f"{daily_hours:.1f} hrs / day")
            e2.metric("Pace (Before Final Review Day)", f"~{topics_per_day} topic(s) / day")

            st.caption("Check off each day as you build momentum instead of cramming:")
            remaining_topics = int(total_topics)
            exam_lines.append(
                f"Exam Prep ({exam_name or 'Upcoming Exam'}): {exam_hours:.1f} hrs over {days_until_exam} days "
                f"({daily_hours:.1f} hrs/day, ~{topics_per_day} topic(s)/day before final review)"
            )
            for day in range(1, days_until_exam + 1):
                if day < days_until_exam:
                    day_topics = min(topics_per_day, remaining_topics)
                    remaining_topics = max(0, remaining_topics - day_topics)
                    if day_topics > 0:
                        task_text = (
                            f"Day {day}: Review {day_topics} topic(s) + practice problems ({daily_hours:.1f} hrs)"
                        )
                    else:
                        task_text = f"Day {day}: Practice problems & weak-spot review ({daily_hours:.1f} hrs)"
                else:
                    task_text = (
                        f"Day {day} (Day Before Exam): Full practice test, light formula review & full sleep ({daily_hours:.1f} hrs)"
                    )
                st.checkbox(task_text, key=f"exam_day_{day}")
                exam_lines.append(f"  - {task_text}")

    # --- Copy / Download Week Summary (Under Charts) ---
    st.divider()
    summary_lines = [
        "=== Weekly Time & Purpose Summary (168 Hours) ===",
        f"Allocated Hours: {allocated_hours:.1f} / 168.0 hrs",
        f"Open Margin & Recharge: {open_margin:.1f} hrs",
        "",
        "Category Breakdown:",
    ]
    for cat, hrs in zip(categories, hours_list):
        pct = (hrs / total_shown * 100) if total_shown > 0 else 0.0
        summary_lines.append(f"  - {cat}: {hrs:.1f} hrs ({pct:.1f}%)")

    summary_lines.extend(
        [
            "",
            f"Service Focus ({service_hours:.1f} hrs/wk): {SERVICE_IDEAS[st.session_state.service_idx]}",
        ]
    )

    if exam_lines:
        summary_lines.append("")
        summary_lines.extend(exam_lines)

    summary_text = "\n".join(summary_lines)

    with st.container(border=True):
        st.markdown("**Save or Copy Your Week Summary**")
        st.download_button(
            label="⬇️ Download Week Summary (.txt)",
            data=summary_text,
            file_name="weekly_time_summary.txt",
            mime="text/plain",
            width="stretch",
        )
        with st.expander("Copy Summary Text"):
            st.code(summary_text, language=None)