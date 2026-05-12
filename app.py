import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

st.set_page_config(
    page_title="Rebel Foods Dashboard",
    layout="wide"
)

st.markdown("""
<style>

.stApp{
    background-color:#1F1F1F;
    color:white;
}

[data-testid="stSidebar"]{
    background-color:#2A2A2A;
}

h1,h2,h3{
    color:white;
}

div[data-testid="metric-container"]{
    background: linear-gradient(135deg, #2A2A2A, #1F1F1F);
    border:1px solid #3A3A3A;
    padding:15px;
    border-radius:15px;
    box-shadow:0px 4px 10px rgba(0,0,0,0.4);
}

div.stPlotlyChart{
    background-color:#2A2A2A;
    padding:10px;
    border-radius:15px;
}

[data-testid="stDataFrame"]{
    background-color:#2A2A2A;
    border-radius:15px;
}

</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():

    df = pd.read_excel(
        "Kittchen PNL Data.xlsx",
        header=1
    )

    df.columns = df.columns.str.strip()

    df["MONTH"] = pd.to_datetime(df["MONTH"])

    df = df.sort_values("MONTH")

    df["MONTH"] = df["MONTH"].dt.strftime("%b-%Y")

    df["GM"] = df["GROSS MARGIN"]

    df["GM%"] = (
        df["GM"] / df["NET REVENUE"]
    ) * 100

    df["CM"] = df["GROSS MARGIN"]

    df["CM%"] = (
        df["CM"] / df["NET REVENUE"]
    ) * 100

    df["EBITDA"] = df["KITCHEN EBITDA"]

    df["VARIANCE%"] = (
        df["VARIANCE"] / df["NET REVENUE"]
    ) * 100

    return df

df = load_data()

st.sidebar.markdown(
    """
    <h1 style='color:#E85C52;'>REBEL FOODS</h1>
    <p style='color:white;'>Kitchen Analytics Dashboard</p>
    """,
    unsafe_allow_html=True
)

st.sidebar.title("Filters")

store_filter = st.sidebar.multiselect(
    "Store",
    df["STORE"].unique()
)

month_filter = st.sidebar.multiselect(
    "Month",
    df["MONTH"].unique()
)

revenue_filter = st.sidebar.multiselect(
    "Revenue Cohort",
    df["REVENUE COHORT"].unique()
)

cm_filter = st.sidebar.multiselect(
    "CM Cohort",
    df["CM COHORT"].unique()
)

ebitda_category_filter = st.sidebar.multiselect(
    "EBITDA Category",
    df["EBITDA CATEGORY"].unique()
)

ebitda_cohort_filter = st.sidebar.multiselect(
    "EBITDA Cohort",
    df["EBITDA COHORT"].unique()
)

gm_range = st.sidebar.slider(
    "GM Range",
    int(df["GM"].min()),
    int(df["GM"].max()),
    (
        int(df["GM"].min()),
        int(df["GM"].max())
    )
)

cm_range = st.sidebar.slider(
    "CM Range",
    int(df["CM"].min()),
    int(df["CM"].max()),
    (
        int(df["CM"].min()),
        int(df["CM"].max())
    )
)

filtered_df = df.copy()

if store_filter:
    filtered_df = filtered_df[
        filtered_df["STORE"].isin(store_filter)
    ]

if month_filter:
    filtered_df = filtered_df[
        filtered_df["MONTH"].isin(month_filter)
    ]

if revenue_filter:
    filtered_df = filtered_df[
        filtered_df["REVENUE COHORT"].isin(revenue_filter)
    ]

if cm_filter:
    filtered_df = filtered_df[
        filtered_df["CM COHORT"].isin(cm_filter)
    ]

if ebitda_category_filter:
    filtered_df = filtered_df[
        filtered_df["EBITDA CATEGORY"].isin(
            ebitda_category_filter
        )
    ]

if ebitda_cohort_filter:
    filtered_df = filtered_df[
        filtered_df["EBITDA COHORT"].isin(
            ebitda_cohort_filter
        )
    ]

filtered_df = filtered_df[
    (filtered_df["GM"] >= gm_range[0]) &
    (filtered_df["GM"] <= gm_range[1]) &
    (filtered_df["CM"] >= cm_range[0]) &
    (filtered_df["CM"] <= cm_range[1])
]

st.title("Rebel Foods Kitchen Dashboard")

st.caption(
    f"Last Updated: {datetime.now().strftime('%d-%b-%Y %H:%M')}"
)

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric(
        "Total Revenue",
        f"₹ {round(filtered_df['NET REVENUE'].sum()/1000000,2)} M"
    )

with k2:
    st.metric(
        "Total EBITDA",
        f"₹ {round(filtered_df['EBITDA'].sum()/1000000,2)} M"
    )

with k3:
    st.metric(
        "Average GM%",
        f"{round(filtered_df['GM%'].mean(),2)}%"
    )

with k4:
    st.metric(
        "Average CM%",
        f"{round(filtered_df['CM%'].mean(),2)}%"
    )

st.markdown("---")

csv = filtered_df.to_csv(index=False).encode('utf-8')

st.download_button(
    "Download Filtered Data",
    csv,
    "filtered_data.csv",
    "text/csv"
)

tab1, tab2 = st.tabs([
    "Kitchen Overview",
    "Revenue Analytics"
])

with tab1:

    left_col, right_col = st.columns([2,1])

    with left_col:

        st.subheader("Kitchen Snapshot")

        table_cols = [
            "STORE",
            "MONTH",
            "NET REVENUE",
            "GM",
            "GM%",
            "EBITDA"
        ]

        st.dataframe(
            filtered_df[table_cols],
            use_container_width=True,
            height=450
        )

    with right_col:

        revenue_data = filtered_df.groupby(
            "MONTH"
        )["NET REVENUE"].sum().reset_index()

        revenue_data["MONTH"] = pd.Categorical(
            revenue_data["MONTH"],
            categories=df["MONTH"].unique(),
            ordered=True
        )

        revenue_data = revenue_data.sort_values(
            "MONTH"
        )

        revenue_fig = px.line(
            revenue_data,
            x="MONTH",
            y="NET REVENUE",
            markers=True
        )

        revenue_fig.update_layout(
            paper_bgcolor="#2A2A2A",
            plot_bgcolor="#2A2A2A",
            font_color="white",
            height=450
        )

        revenue_fig.update_traces(
            line_color="#E85C52",
            line_width=4
        )

        st.plotly_chart(
            revenue_fig,
            use_container_width=True
        )

with tab2:

    chart1, chart2 = st.columns(2)

    with chart1:

        cohort_data = filtered_df.groupby(
            "REVENUE COHORT"
        )["NET REVENUE"].sum().reset_index()

        cohort_fig = px.pie(
            cohort_data,
            names="REVENUE COHORT",
            values="NET REVENUE",
            hole=0.6
        )

        cohort_fig.update_layout(
            paper_bgcolor="#2A2A2A",
            font_color="white",
            height=400
        )

        st.plotly_chart(
            cohort_fig,
            use_container_width=True
        )

    with chart2:

        ebitda_data = filtered_df.groupby(
            "MONTH"
        )["EBITDA"].sum().reset_index()

        ebitda_data["MONTH"] = pd.Categorical(
            ebitda_data["MONTH"],
            categories=df["MONTH"].unique(),
            ordered=True
        )

        ebitda_data = ebitda_data.sort_values(
            "MONTH"
        )

        ebitda_fig = px.bar(
            ebitda_data,
            x="MONTH",
            y="EBITDA"
        )

        ebitda_fig.update_layout(
            paper_bgcolor="#2A2A2A",
            plot_bgcolor="#2A2A2A",
            font_color="white",
            height=400
        )

        ebitda_fig.update_traces(
            marker_color="#F2B824"
        )

        st.plotly_chart(
            ebitda_fig,
            use_container_width=True
        )

st.subheader("Revenue by City")

city_data = filtered_df.groupby(
    "CITY"
)["NET REVENUE"].sum().reset_index()

city_fig = px.bar(
    city_data,
    x="CITY",
    y="NET REVENUE"
)

city_fig.update_layout(
    paper_bgcolor="#2A2A2A",
    plot_bgcolor="#2A2A2A",
    font_color="white"
)

city_fig.update_traces(
    marker_color="#5A5DFF"
)

st.plotly_chart(
    city_fig,
    use_container_width=True
)

top_store = filtered_df.groupby(
    "STORE"
)["NET REVENUE"].sum().reset_index()

top_store = top_store.sort_values(
    "NET REVENUE",
    ascending=False
).head(10)

st.subheader("Top 10 Stores")

st.dataframe(
    top_store,
    use_container_width=True
)

st.markdown("---")

st.title("Variance Level PNL")

def variance_bucket(x):

    if x < 2:
        return "(a) Var < 2%"

    elif x < 3:
        return "(b) Var 2% to 3%"

    elif x < 5:
        return "(c) Var 3% to 5%"

    else:
        return "(d) Var > 5%"

df["VAR_BUCKET"] = df["VARIANCE%"].apply(
    variance_bucket
)

variance_filter = st.multiselect(
    "Variance Category",
    df["VAR_BUCKET"].unique()
)

variance_df = df.copy()

if variance_filter:
    variance_df = variance_df[
        variance_df["VAR_BUCKET"].isin(
            variance_filter
        )
    ]

def revenue_bucket(x):

    if x < 1500000:
        return "(a) Below INR 15 lacs"

    elif x < 2500000:
        return "(b) INR 15 to 25 lacs"

    elif x < 3500000:
        return "(c) INR 25 to 35 lacs"

    elif x < 4500000:
        return "(d) INR 35 to 45 lacs"

    else:
        return "(e) Above INR 45 lacs"

variance_df["REVENUE CATEGORY"] = variance_df[
    "NET REVENUE"
].apply(revenue_bucket)

month_order = sorted(
    variance_df["MONTH"].unique(),
    key=lambda x: pd.to_datetime(
        x,
        format="%b-%Y"
    )
)

st.subheader(
    "Variance by Revenue Category - Store %"
)

variance_table = variance_df.pivot_table(
    values="VARIANCE%",
    index="REVENUE CATEGORY",
    columns="MONTH",
    aggfunc="mean"
)

variance_table = variance_table.reindex(
    columns=month_order
)

variance_table = variance_table.round(2)

st.dataframe(
    variance_table,
    use_container_width=True
)

st.subheader(
    "Variance by Revenue Category - Store Count"
)

store_count_table = variance_df.pivot_table(
    values="STORE",
    index="REVENUE CATEGORY",
    columns="MONTH",
    aggfunc="count"
)

store_count_table = store_count_table.reindex(
    columns=month_order
)

st.dataframe(
    store_count_table,
    use_container_width=True
)

v1, v2 = st.columns(2)

with v1:

    variance_chart = variance_df.groupby(
        "MONTH"
    )["VARIANCE%"].mean().reset_index()

    variance_chart["MONTH"] = pd.Categorical(
        variance_chart["MONTH"],
        categories=month_order,
        ordered=True
    )

    variance_chart = variance_chart.sort_values(
        "MONTH"
    )

    variance_fig = px.line(
        variance_chart,
        x="MONTH",
        y="VARIANCE%",
        markers=True
    )

    variance_fig.update_layout(
        paper_bgcolor="#2A2A2A",
        plot_bgcolor="#2A2A2A",
        font_color="white"
    )

    variance_fig.update_traces(
        line_color="#5A5DFF",
        line_width=4
    )

    st.plotly_chart(
        variance_fig,
        use_container_width=True
    )

with v2:

    store_chart = variance_df.groupby(
        "MONTH"
    )["STORE"].count().reset_index()

    store_chart["MONTH"] = pd.Categorical(
        store_chart["MONTH"],
        categories=month_order,
        ordered=True
    )

    store_chart = store_chart.sort_values(
        "MONTH"
    )

    store_fig = px.bar(
        store_chart,
        x="MONTH",
        y="STORE"
    )

    store_fig.update_layout(
        paper_bgcolor="#2A2A2A",
        plot_bgcolor="#2A2A2A",
        font_color="white"
    )

    store_fig.update_traces(
        marker_color="#F2B824"
    )

    st.plotly_chart(
        store_fig,
        use_container_width=True
    )

with st.expander("Business Insights"):

    st.write(
        "• Revenue trend is improving month on month"
    )

    st.write(
        "• High revenue kitchens show better EBITDA performance"
    )

    st.write(
        "• Variance is lower in higher revenue categories"
    )