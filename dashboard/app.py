import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="🌍 Global Technology Industry Intelligence Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# LOAD CUSTOM CSS
# ==========================================================

css_file = Path(__file__).parent / "style.css"

if css_file.exists():
    with open(css_file) as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

# ==========================================================
# LOAD DATA
# ==========================================================

@st.cache_data
def load_data():

    BASE_DIR = Path(__file__).resolve().parent.parent

    csv_path = BASE_DIR / "data" / "layoffs.csv"

    df = pd.read_csv(csv_path)

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    df["Year"] = df["date"].dt.year

    df["Month"] = df["date"].dt.strftime("%b")

    df["total_laid_off"] = pd.to_numeric(
        df["total_laid_off"],
        errors="coerce"
    ).fillna(0)

    df["funds_raised"] = pd.to_numeric(
        df["funds_raised"],
        errors="coerce"
    ).fillna(0)

    return df


df = load_data()

# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.image(
    "https://img.icons8.com/color/96/artificial-intelligence.png",
    width=80
)

st.sidebar.markdown("## Dashboard Filters")

country = st.sidebar.multiselect(
    "🌍 Country",
    sorted(df["country"].dropna().unique()),
    default=sorted(df["country"].dropna().unique())
)

industry = st.sidebar.multiselect(
    "🏭 Industry",
    sorted(df["industry"].dropna().unique()),
    default=sorted(df["industry"].dropna().unique())
)

stage = st.sidebar.multiselect(
    "🚀 Company Stage",
    sorted(df["stage"].dropna().unique()),
    default=sorted(df["stage"].dropna().unique())
)

year = st.sidebar.multiselect(
    "📅 Year",
    sorted(df["Year"].dropna().unique()),
    default=sorted(df["Year"].dropna().unique())
)

# ==========================================================
# FILTER DATA
# ==========================================================

filtered_df = df[
    (df["country"].isin(country))
    &
    (df["industry"].isin(industry))
    &
    (df["stage"].isin(stage))
    &
    (df["Year"].isin(year))
]

# ==========================================================
# HEADER
# ==========================================================

st.markdown(
"""
<div style="
padding:25px;
border-radius:15px;
background:linear-gradient(90deg,#0f172a,#1d4ed8);
color:white;
text-align:center;
">

<h1>🌍 Global Technology Industry Intelligence Dashboard</h1>

<p style="font-size:18px">
Interactive Executive Analytics Dashboard
</p>

</div>
""",
unsafe_allow_html=True
)

st.write("")

# ==========================================================
# KPI VALUES
# ==========================================================

total_layoffs = int(
    filtered_df["total_laid_off"].sum()
)

companies = filtered_df["company"].nunique()

countries = filtered_df["country"].nunique()

industries = filtered_df["industry"].nunique()

funding = int(
    filtered_df["funds_raised"].sum()
)

average_layoffs = int(
    filtered_df["total_laid_off"].mean()
) if len(filtered_df) else 0

# ==========================================================
# KPI ROW
# ==========================================================

k1,k2,k3,k4,k5,k6 = st.columns(6)

k1.metric(
    "👥 Layoffs",
    f"{total_layoffs:,}"
)

k2.metric(
    "🏢 Companies",
    companies
)

k3.metric(
    "🌎 Countries",
    countries
)

k4.metric(
    "🏭 Industries",
    industries
)

k5.metric(
    "💰 Funding",
    f"${funding:,} M"
)

k6.metric(
    "📈 Avg Layoffs",
    f"{average_layoffs:,}"
)

st.markdown("---")

#########################################################
# DASHBOARD SECTION
#########################################################

left,right = st.columns(2)

with left:

    yearly = (
        filtered_df
        .groupby("Year")["total_laid_off"]
        .sum()
        .reset_index()
    )

    fig = px.line(
        yearly,
        x="Year",
        y="total_laid_off",
        markers=True,
        title="📈 Yearly Layoff Trend"
    )

    fig.update_layout(
        height=430,
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    monthly = (
        filtered_df
        .groupby("Month")["total_laid_off"]
        .sum()
        .reset_index()
    )

    months = [
        "Jan","Feb","Mar","Apr","May","Jun",
        "Jul","Aug","Sep","Oct","Nov","Dec"
    ]

    monthly["Month"] = pd.Categorical(
        monthly["Month"],
        categories=months,
        ordered=True
    )

    monthly = monthly.sort_values("Month")

    fig = px.bar(
        monthly,
        x="Month",
        y="total_laid_off",
        color="total_laid_off",
        title="📅 Monthly Layoff Trend",
        color_continuous_scale="Blues"
    )

    fig.update_layout(
        height=430,
        template="plotly_white",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.markdown("---")
#########################################################
# TOP COMPANIES & TOP INDUSTRIES
#########################################################

col1, col2 = st.columns(2)

with col1:

    company_df = (
        filtered_df.groupby("company")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        company_df,
        x="total_laid_off",
        y="company",
        orientation="h",
        color="total_laid_off",
        color_continuous_scale="Blues",
        title="🏢 Top 10 Companies by Layoffs"
    )

    fig.update_layout(
        template="plotly_white",
        height=500,
        yaxis={"categoryorder":"total ascending"},
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    industry_df = (
        filtered_df.groupby("industry")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        industry_df,
        x="total_laid_off",
        y="industry",
        orientation="h",
        color="total_laid_off",
        color_continuous_scale="Teal",
        title="🏭 Top Industries by Layoffs"
    )

    fig.update_layout(
        template="plotly_white",
        height=500,
        yaxis={"categoryorder":"total ascending"},
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

#########################################################
# TREEMAP & STAGE DISTRIBUTION
#########################################################

col1, col2 = st.columns(2)

with col1:

    tree = (
        filtered_df.groupby("industry")["total_laid_off"]
        .sum()
        .reset_index()
    )

    fig = px.treemap(
        tree,
        path=["industry"],
        values="total_laid_off",
        color="total_laid_off",
        color_continuous_scale="Blues",
        title="🌳 Layoffs by Industry"
    )

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    stage = (
        filtered_df.groupby("stage")["total_laid_off"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        stage,
        names="stage",
        values="total_laid_off",
        hole=0.55,
        title="🚀 Layoffs by Company Stage"
    )

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

#########################################################
# COUNTRY ANALYSIS
#########################################################

country_df = (
    filtered_df.groupby("country")["total_laid_off"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)

fig = px.bar(
    country_df,
    x="country",
    y="total_laid_off",
    color="total_laid_off",
    color_continuous_scale="Viridis",
    title="🌍 Top Countries by Layoffs"
)

fig.update_layout(
    template="plotly_white",
    height=500,
    coloraxis_showscale=False
)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

#########################################################
# DATA TABLE
#########################################################

with st.expander("📋 View Detailed Dataset", expanded=False):

    display_df = filtered_df[
        [
            "company",
            "country",
            "industry",
            "stage",
            "total_laid_off",
            "funds_raised",
            "date",
        ]
    ].sort_values(
        by="total_laid_off",
        ascending=False
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        height=450
    )

    st.download_button(
        "⬇ Download Filtered Dataset",
        display_df.to_csv(index=False),
        "filtered_layoffs.csv",
        "text/csv"
    )

#########################################################
# FOOTER
#########################################################

st.markdown("---")

st.markdown(
"""
<div style='text-align:center;padding:20px;'>

### 📊 Global Technology Industry Intelligence Dashboard

Built using **Python • Streamlit • Plotly • Pandas**

Developed as part of an **M.Sc. Data Science** project.

</div>
""",
unsafe_allow_html=True
)