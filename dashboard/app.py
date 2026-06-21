"""
Streamlit Dashboard for MLRF Constituency Data

Run from project root:
    python -m streamlit run dashboard/app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Meghalaya Constituency Dashboard",
    layout="wide"
)


@st.cache_data
def load_data():
    data_path = Path("data/sample_meghalaya_constituency_data.csv")

    if not data_path.exists():
        st.error(
            "Dataset not found. Please ensure the file exists at: "
            "data/sample_meghalaya_constituency_data.csv"
        )
        st.stop()

    return pd.read_csv(data_path)


df = load_data()

# Create derived columns for dashboard use
df["Fund_Utilization_Score"] = (
    df["Constituency_Fund_Utilized_Pct"] / 100
)

df["Development_Index"] = (
    df["Literacy_Rate_Pct"] +
    df["Internet_4G_Coverage_Pct"] +
    df["JJM_Functional_Tap_Connections_Pct"] +
    df["Pucca_Road_Pct"]
) / 4


st.title("Meghalaya Constituency Data Dashboard")
st.write(
    "Interactive dashboard to explore constituency-level development indicators "
    "across Meghalaya."
)


st.sidebar.header("Filters")

regions = ["All"] + sorted(df["Region"].dropna().unique().tolist())
selected_region = st.sidebar.selectbox("Select Region", regions)

filtered_df = df.copy()

if selected_region != "All":
    filtered_df = filtered_df[filtered_df["Region"] == selected_region]

districts = ["All"] + sorted(filtered_df["District"].dropna().unique().tolist())
selected_district = st.sidebar.selectbox("Select District", districts)

if selected_district != "All":
    filtered_df = filtered_df[filtered_df["District"] == selected_district]


indicator_options = {
    "Literacy Rate (%)": "Literacy_Rate_Pct",
    "JJM Tap Coverage (%)": "JJM_Functional_Tap_Connections_Pct",
    "PM Awas Completion (%)": "PM_Awas_Completion_Pct",
    "Pucca Road (%)": "Pucca_Road_Pct",
    "4G Coverage (%)": "Internet_4G_Coverage_Pct",
    "Fund Utilisation (%)": "Constituency_Fund_Utilized_Pct",
    "Fund Utilisation Score": "Fund_Utilization_Score",
    "Development Index": "Development_Index",
    "BPL Households (%)": "BPL_Households_Pct",
    "MGNREGS Person-Days": "MGNREGS_Person_Days_FY2425",
    "PM-KISAN Beneficiaries": "PM_KISAN_Beneficiaries",
}

selected_indicator_label = st.sidebar.selectbox(
    "Choose Indicator for Top/Bottom 5",
    list(indicator_options.keys())
)

selected_indicator = indicator_options[selected_indicator_label]


st.subheader("Filtered Dataset Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Constituencies", len(filtered_df))

with col2:
    st.metric("Districts", filtered_df["District"].nunique())

with col3:
    st.metric("Regions", filtered_df["Region"].nunique())


st.subheader("Selected Constituency Profile")

constituency_list = sorted(filtered_df["Constituency_Name"].dropna().unique().tolist())

if len(constituency_list) == 0:
    st.warning("No constituencies found for the selected filters.")
    st.stop()

selected_constituency = st.selectbox(
    "Select Constituency",
    constituency_list
)

selected_row = filtered_df[
    filtered_df["Constituency_Name"] == selected_constituency
].iloc[0]


profile_col1, profile_col2, profile_col3 = st.columns(3)

with profile_col1:
    st.metric("Literacy Rate (%)", f"{selected_row['Literacy_Rate_Pct']:.1f}%")

with profile_col2:
    st.metric(
        "JJM Tap Coverage (%)",
        f"{selected_row['JJM_Functional_Tap_Connections_Pct']:.1f}%"
    )

with profile_col3:
    st.metric(
        "Fund Utilisation (%)",
        f"{selected_row['Constituency_Fund_Utilized_Pct']:.1f}%"
    )

profile_col4, profile_col5, profile_col6 = st.columns(3)

with profile_col4:
    st.metric("Pucca Road (%)", f"{selected_row['Pucca_Road_Pct']:.1f}%")

with profile_col5:
    st.metric("4G Coverage (%)", f"{selected_row['Internet_4G_Coverage_Pct']:.1f}%")

with profile_col6:
    st.metric("BPL Households (%)", f"{selected_row['BPL_Households_Pct']:.1f}%")


profile_col7, profile_col8 = st.columns(2)

with profile_col7:
    st.metric(
        "Fund Utilisation Score",
        f"{selected_row['Fund_Utilization_Score']:.2f}"
    )

with profile_col8:
    st.metric(
        "Development Index",
        f"{selected_row['Development_Index']:.2f}"
    )


st.write("### Key Facts")
st.write(
    {
        "Constituency ID": selected_row["Constituency_ID"],
        "District": selected_row["District"],
        "Region": selected_row["Region"],
        "Electorate 2023": int(selected_row["Electorate_2023"]),
        "Primary Occupation": selected_row["Primary_Occupation"],
    }
)


st.subheader(f"Top 5 and Bottom 5 Constituencies by {selected_indicator_label}")

left, right = st.columns(2)

top5 = filtered_df.nlargest(5, selected_indicator)[
    ["Constituency_Name", "District", "Region", selected_indicator]
]

bottom5 = filtered_df.nsmallest(5, selected_indicator)[
    ["Constituency_Name", "District", "Region", selected_indicator]
]

with left:
    st.write("### Top 5")
    st.dataframe(top5, use_container_width=True)
    st.bar_chart(top5.set_index("Constituency_Name")[selected_indicator])

with right:
    st.write("### Bottom 5")
    st.dataframe(bottom5, use_container_width=True)
    st.bar_chart(bottom5.set_index("Constituency_Name")[selected_indicator])


st.subheader("Regional Average Comparison")

regional_avg = filtered_df.groupby("Region")[
    [
        "Literacy_Rate_Pct",
        "JJM_Functional_Tap_Connections_Pct",
        "Pucca_Road_Pct",
        "Internet_4G_Coverage_Pct",
        "Constituency_Fund_Utilized_Pct",
        "Fund_Utilization_Score",
        "Development_Index",
    ]
].mean().round(2)

st.dataframe(regional_avg, use_container_width=True)
st.bar_chart(regional_avg)


with st.expander("View Filtered Data"):
    st.dataframe(filtered_df, use_container_width=True)