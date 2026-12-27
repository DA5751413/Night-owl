from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "outputs"
SUMMARY = OUTPUT / "summary.json"
ANSWERS = OUTPUT / "answer_table.csv"

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

@st.cache_data
def load_data():
    if not SUMMARY.exists():
        raise FileNotFoundError(
            "summary.json missing. Run analyze_night_owl.py first."
        )

    with SUMMARY.open(encoding="utf-8") as file:
        summary = json.load(file)

    answers = (
        pd.read_csv(ANSWERS)
        if ANSWERS.exists()
        else pd.DataFrame()
    )

    return summary, answers


st.title("🌙 ZIPPTO NIGHT OWL")
st.caption("Business Intelligence | Night Operations Analytics")

try:
    data, answers = load_data()
except (FileNotFoundError, ValueError, json.JSONDecodeError) as error:
    st.error(str(error))
    st.stop()

night = float(data["night_contribution_per_order_inr"])
day = float(data["day_contribution_per_order_inr"])

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select dashboard",
    [
        "Executive Overview",
        "Night Profitability",
        "City Analytics",
        "Experiment Analysis",
        "Business Questions"
    ]
)

if page == "Executive Overview":

    st.header("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Delivered Orders",
        f"{data['clean_delivered_orders']:,}"
    )

    c2.metric(
        "Night Orders",
        f"{data['night_orders_since_launch']:,}"
    )

    c3.metric(
        "Night Contribution / Order",
        f"₹{night:,.2f}",
        delta=f"{night-day:,.2f} INR vs day"
    )

    c4.metric(
        "Day Contribution / Order",
        f"₹{day:,.2f}"
    )

    st.subheader("Night vs Day Contribution")

    df = pd.DataFrame({
        "Period": ["Night", "Day"],
        "Contribution": [night, day]
    })

    fig = px.bar(
        df,
        x="Period",
        y="Contribution",
        color="Period",
        text="Contribution",
        title="Contribution per Order (INR)"
    )

    st.plotly_chart(fig, use_container_width=True)

    if night < 0:
        st.error("Night operations are currently loss-making.")
    else:
        st.success("Night operations are contribution-positive.")

    st.subheader("Fixed Night Store Costs")
    st.metric(
        "Total Fixed Cost",
        f"₹{data['night_store_fixed_cost_inr']:,.2f}"
    )

elif page == "Night Profitability":

    st.header("Night Profitability")

    c1, c2 = st.columns(2)

    c1.metric("Night Contribution", f"₹{night:,.2f}")
    c2.metric("Day Contribution", f"₹{day:,.2f}")

    comparison = pd.DataFrame({
        "Period": ["Night", "Day"],
        "Contribution": [night, day]
    })

    fig = px.bar(
        comparison,
        x="Period",
        y="Contribution",
        color="Period",
        text_auto=".2f"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.write(
        "Night fixed cost per order:",
        f"₹{data['night_store_fixed_cost_per_night_order_inr']:,.2f}"
    )

    st.write(
        "Number of night-enabled stores:",
        data["night_store_count"]
    )

elif page == "City Analytics":

    st.header("City-wise Night Profitability")

    city_data = pd.DataFrame(
        list(
            data["city_night_contribution_per_order_inr"].items()
        ),
        columns=["City", "Contribution"]
    )

    fig = px.bar(
        city_data,
        x="City",
        y="Contribution",
        color="Contribution",
        text_auto=".2f",
        title="Contribution per Night Order by City"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        city_data.sort_values("Contribution"),
        use_container_width=True
    )

    worst = city_data.loc[
        city_data["Contribution"].idxmin()
    ]

    st.warning(
        f"Lowest-performing city: {worst['City']} "
        f"(₹{worst['Contribution']:.2f} per order)"
    )

elif page == "Experiment Analysis":

    st.header("Free Delivery Experiment")

    experiment = pd.DataFrame(
        list(data["experiment_night_orders_per_user"].items()),
        columns=["Group", "Night Orders per User"]
    )

    fig = px.bar(
        experiment,
        x="Group",
        y="Night Orders per User",
        color="Group",
        text_auto=".3f"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.metric(
        "Experiment Lift",
        f"{data['experiment_lift_percent']:.2f}%"
    )

    st.dataframe(experiment, use_container_width=True)

elif page == "Business Questions":

    st.header("Business Questions and Answers")

    if answers.empty:
        st.warning("Answer table is not available.")
    else:
        st.dataframe(
            answers,
            use_container_width=True,
            hide_index=True
        )

        csv = answers.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Business Answers CSV",
            data=csv,
            file_name="zippto_business_answers.csv",
            mime="text/csv"
        )

st.divider()

st.caption(
    "Zippto Night Owl | Business Analytics Dashboard"
)
