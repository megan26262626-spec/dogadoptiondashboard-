import streamlit as st
import pandas as pd
import plotly.express as px
import html

# -----------------------------
# Page setting
# -----------------------------
st.set_page_config(
    page_title="Dog Adoption Dashboard",
    page_icon="🐶",
    layout="wide"
)

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #FAF7F2;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1280px;
    }

    .hero {
        background: linear-gradient(135deg, #FFF3D6 0%, #FFE1C6 55%, #FAD6A5 100%);
        padding: 2.2rem;
        border-radius: 28px;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(82, 62, 42, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.65);
    }

    .hero h1 {
        color: #3A2E25;
        font-size: 2.8rem;
        line-height: 1.15;
        margin-bottom: 0.7rem;
        letter-spacing: -0.03em;
    }

    .hero p {
        color: #6B5E53;
        font-size: 1.08rem;
        line-height: 1.7;
        max-width: 880px;
        margin-bottom: 0;
    }

   .metric-card {
    background-color: #FFFFFF;
    padding: 1.6rem 1.2rem;
    border-radius: 20px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    border: 1px solid #F0E6DC;
    text-align: center;
    margin-bottom: 2rem;
    }
    div[data-testid="stTabs"] {
        margin-top: 1.5rem;
    }

    div[data-testid="stTabs"] button {
        padding: 0.8rem 1.4rem;
        font-size: 1rem;
    }

    .metric-card h3 {
        color: #8A6F5A;
        font-size: 0.92rem;
        margin-bottom: 0.45rem;
        font-weight: 650;
    }

    .metric-card p {
        color: #3A2E25;
        font-size: 1.9rem;
        font-weight: 800;
        margin: 0;
    }

    .section-title {
        font-size: 1.45rem;
        font-weight: 800;
        color: #3A2E25;
        margin-top: 1.2rem;
        margin-bottom: 0.35rem;
    }

    .section-note {
        color: #7A6A5F;
        font-size: 0.98rem;
        margin-bottom: 1rem;
    }

    .info-box {
        background-color: #FFFFFF;
        padding: 1rem 1.15rem;
        border-radius: 18px;
        border: 1px solid #F0E6DC;
        box-shadow: 0 4px 14px rgba(82, 62, 42, 0.06);
        margin-bottom: 1rem;
        color: #5F5147;
        line-height: 1.65;
    }

    ..dog-card {
    background-color: #FFFFFF;
    border-radius: 22px;
    padding: 1rem;
    box-shadow: 0 4px 14px rgba(0,0,0,0.07);
    border: 1px solid #F0E6DC;
    margin-bottom: 1.5rem;
    }

    .dog-card img {
        width: 100%;
        height: 260px;
        object-fit: cover;
        border-radius: 18px;
        margin-bottom: 0.9rem;
    }

    .dog-card h4 {
        color: #3A2E25;
        font-size: 1.1rem;
        margin-bottom: 0.5rem;
    }

    .dog-card p {
        color: #6B5E53;
        font-size: 0.92rem;
        line-height: 1.5;
        margin: 0.2rem 0;
    }
    div[data-testid="stSidebar"] {
        background-color: #FFF8EC;
        border-right: 1px solid #F0E6DC;
    }

    div[data-testid="stMetricValue"] {
        color: #3A2E25;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #FFF8EC;
        border-radius: 999px;
        padding: 0.6rem 1.1rem;
        color: #6B5E53;
        font-weight: 700;
        border: 1px solid #F0E6DC;
    }

    .stTabs [aria-selected="true"] {
        background-color: #D99A6C !important;
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Helper functions
# -----------------------------
COLOR_PALETTE = ["#D99A6C", "#F2C078", "#A98467", "#ADC178", "#6C584C", "#CDB4A7"]


def metric_card(title, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <h3>{title}</h3>
            <p>{value}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_fig(fig):
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(size=18, color="#3A2E25"),
        font=dict(size=13, color="#5F5147"),
        margin=dict(l=20, r=20, t=60, b=30),
        legend_title_text="",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#F0E6DC")
    return fig


def safe_group_count(data, column):
    if column not in data.columns or data.empty:
        return pd.DataFrame(columns=[column, "count"])
    return (
        data.groupby(column)
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


# -----------------------------
# Hero section
# -----------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🐶 Dog Adoption Dashboard</h1>
        <p>
        An interactive dashboard for exploring dog adoption information in Taiwan.
        This dashboard helps users understand where adoptable dogs are located,
        what profiles are most common, and which shelters may need more adoption visibility.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Load data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("processed/processed_dog_adoption_data.csv")

    # Convert date columns if they exist
    for col in ["open_date", "created_at", "updated_at"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    return df


df = load_data()

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.markdown("## 🐾 Filters")
st.sidebar.write("Use the filters below to explore different groups of adoptable dogs.")

city_options = ["All"] + sorted(df["city"].dropna().astype(str).unique().tolist())
selected_city = st.sidebar.selectbox("City", city_options)

body_options = ["All"] + sorted(df["body_type"].dropna().astype(str).unique().tolist())
selected_body = st.sidebar.selectbox("Body Type", body_options)

gender_options = ["All"] + sorted(df["gender"].dropna().astype(str).unique().tolist())
selected_gender = st.sidebar.selectbox("Gender", gender_options)

age_options = ["All"] + sorted(df["age_group"].dropna().astype(str).unique().tolist())
selected_age = st.sidebar.selectbox("Age Group", age_options)

if "adoption_readiness" in df.columns:
    readiness_options = ["All"] + sorted(df["adoption_readiness"].dropna().astype(str).unique().tolist())
    selected_readiness = st.sidebar.selectbox("Adoption Readiness", readiness_options)
else:
    selected_readiness = "All"

st.sidebar.markdown("---")
st.sidebar.caption("Data source: Taiwan animal adoption open data")
st.sidebar.caption("Front-end: Streamlit | Visualization: Plotly")

# -----------------------------
# Apply filters
# -----------------------------
filtered_df = df.copy()

if selected_city != "All":
    filtered_df = filtered_df[filtered_df["city"].astype(str) == selected_city]

if selected_body != "All":
    filtered_df = filtered_df[filtered_df["body_type"].astype(str) == selected_body]

if selected_gender != "All":
    filtered_df = filtered_df[filtered_df["gender"].astype(str) == selected_gender]

if selected_age != "All":
    filtered_df = filtered_df[filtered_df["age_group"].astype(str) == selected_age]

if selected_readiness != "All" and "adoption_readiness" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["adoption_readiness"].astype(str) == selected_readiness]

# -----------------------------
# KPI section
# -----------------------------
st.markdown('<div class="section-title">Overview</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-note">A quick summary of the currently selected dog adoption records.</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    metric_card("Total Dogs", f"{len(filtered_df):,}")

with col2:
    metric_card("Cities", f"{filtered_df['city'].nunique():,}")

with col3:
    metric_card("Shelters", f"{filtered_df['shelter_name'].nunique():,}")

with col4:
    metric_card("Breeds", f"{filtered_df['breed'].nunique():,}")

# -----------------------------
# Tabs
# -----------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "📍 Location Analysis",
    "🐕 Dog Profile",
    "🔎 Adoption Search"
])

# -----------------------------
# Tab 1: Overview
# -----------------------------
with tab1:
    st.markdown('<div class="section-title">Dashboard Summary</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="info-box">
        This page provides a high-level view of adoptable dogs based on the selected filters.
        The charts summarize city distribution, body type composition, gender distribution,
        and adoption readiness.
        </div>
        """,
        unsafe_allow_html=True
    )

    col_a, col_b = st.columns(2)

    with col_a:
        city_count = safe_group_count(filtered_df, "city")

        fig_city = px.bar(
            city_count,
            x="city",
            y="count",
            title="Number of Adoptable Dogs by City",
            labels={"city": "City", "count": "Number of Dogs"},
            color_discrete_sequence=["#D99A6C"]
        )
        fig_city = style_fig(fig_city)
        st.plotly_chart(fig_city, use_container_width=True)

    with col_b:
        body_count = safe_group_count(filtered_df, "body_type")

        fig_body = px.pie(
            body_count,
            names="body_type",
            values="count",
            title="Dog Body Type Distribution",
            color_discrete_sequence=COLOR_PALETTE,
            hole=0.38
        )
        fig_body = style_fig(fig_body)
        st.plotly_chart(fig_body, use_container_width=True)

    col_c, col_d = st.columns(2)

    with col_c:
        gender_count = safe_group_count(filtered_df, "gender")

        fig_gender = px.pie(
            gender_count,
            names="gender",
            values="count",
            title="Gender Distribution",
            color_discrete_sequence=COLOR_PALETTE,
            hole=0.38
        )
        fig_gender = style_fig(fig_gender)
        st.plotly_chart(fig_gender, use_container_width=True)

    with col_d:
        if "adoption_readiness" in filtered_df.columns:
            readiness_count = safe_group_count(filtered_df, "adoption_readiness")

            fig_ready = px.bar(
                readiness_count,
                x="adoption_readiness",
                y="count",
                title="Adoption Readiness Status",
                labels={"adoption_readiness": "Adoption Readiness", "count": "Number of Dogs"},
                color="adoption_readiness",
                color_discrete_sequence=COLOR_PALETTE
            )
            fig_ready = style_fig(fig_ready)
            st.plotly_chart(fig_ready, use_container_width=True)
        else:
            st.info("No adoption_readiness column found in the dataset.")

# -----------------------------
# Tab 2: Location Analysis
# -----------------------------
with tab2:
    st.markdown('<div class="section-title">Location Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-note">Explore which cities and shelters currently have more adoptable dogs.</div>',
        unsafe_allow_html=True
    )

    col_e, col_f = st.columns(2)

    with col_e:
        top_cities = safe_group_count(filtered_df, "city").head(12)

        fig_top_city = px.bar(
            top_cities,
            x="count",
            y="city",
            orientation="h",
            title="Top Cities by Number of Dogs",
            labels={"count": "Number of Dogs", "city": "City"},
            color_discrete_sequence=["#A98467"]
        )
        fig_top_city.update_yaxes(autorange="reversed")
        fig_top_city = style_fig(fig_top_city)
        st.plotly_chart(fig_top_city, use_container_width=True)

    with col_f:
        top_shelters = safe_group_count(filtered_df, "shelter_name").head(12)

        fig_shelter = px.bar(
            top_shelters,
            x="count",
            y="shelter_name",
            orientation="h",
            title="Top Shelters by Number of Dogs",
            labels={"count": "Number of Dogs", "shelter_name": "Shelter"},
            color_discrete_sequence=["#ADC178"]
        )
        fig_shelter.update_yaxes(autorange="reversed")
        fig_shelter = style_fig(fig_shelter)
        st.plotly_chart(fig_shelter, use_container_width=True)

    if "city" in filtered_df.columns and "body_type" in filtered_df.columns:
        st.markdown('<div class="section-title">City × Body Type</div>', unsafe_allow_html=True)

        city_body = (
            filtered_df.groupby(["city", "body_type"])
            .size()
            .reset_index(name="count")
        )

        fig_city_body = px.bar(
            city_body,
            x="city",
            y="count",
            color="body_type",
            title="Body Type Composition by City",
            labels={"city": "City", "count": "Number of Dogs", "body_type": "Body Type"},
            color_discrete_sequence=COLOR_PALETTE
        )
        fig_city_body = style_fig(fig_city_body)
        st.plotly_chart(fig_city_body, use_container_width=True)

# -----------------------------
# Tab 3: Dog Profile
# -----------------------------
with tab3:
    st.markdown('<div class="section-title">Dog Profile Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-note">Understand the most common breeds, ages, body types, and health-related indicators.</div>',
        unsafe_allow_html=True
    )

    col_g, col_h = st.columns(2)

    with col_g:
        top_breeds = safe_group_count(filtered_df, "breed").head(10)

        fig_breed = px.bar(
            top_breeds,
            x="count",
            y="breed",
            orientation="h",
            title="Top 10 Dog Breeds",
            labels={"count": "Number of Dogs", "breed": "Breed"},
            color_discrete_sequence=["#D99A6C"]
        )
        fig_breed.update_yaxes(autorange="reversed")
        fig_breed = style_fig(fig_breed)
        st.plotly_chart(fig_breed, use_container_width=True)

    with col_h:
        age_count = safe_group_count(filtered_df, "age_group")

        fig_age = px.pie(
            age_count,
            names="age_group",
            values="count",
            title="Age Group Distribution",
            color_discrete_sequence=COLOR_PALETTE,
            hole=0.38
        )
        fig_age = style_fig(fig_age)
        st.plotly_chart(fig_age, use_container_width=True)

    col_i, col_j = st.columns(2)

    with col_i:
        if "sterilization" in filtered_df.columns:
            sterilization_count = safe_group_count(filtered_df, "sterilization")

            fig_sterilization = px.bar(
                sterilization_count,
                x="sterilization",
                y="count",
                title="Sterilization Status",
                labels={"sterilization": "Sterilization", "count": "Number of Dogs"},
                color="sterilization",
                color_discrete_sequence=COLOR_PALETTE
            )
            fig_sterilization = style_fig(fig_sterilization)
            st.plotly_chart(fig_sterilization, use_container_width=True)

    with col_j:
        if "rabies_vaccine" in filtered_df.columns:
            vaccine_count = safe_group_count(filtered_df, "rabies_vaccine")

            fig_vaccine = px.bar(
                vaccine_count,
                x="rabies_vaccine",
                y="count",
                title="Rabies Vaccine Status",
                labels={"rabies_vaccine": "Rabies Vaccine", "count": "Number of Dogs"},
                color="rabies_vaccine",
                color_discrete_sequence=COLOR_PALETTE
            )
            fig_vaccine = style_fig(fig_vaccine)
            st.plotly_chart(fig_vaccine, use_container_width=True)

    if "color" in filtered_df.columns:
        color_count = safe_group_count(filtered_df, "color").head(12)

        fig_color = px.bar(
            color_count,
            x="count",
            y="color",
            orientation="h",
            title="Top Dog Colors",
            labels={"count": "Number of Dogs", "color": "Color"},
            color_discrete_sequence=["#CDB4A7"]
        )
        fig_color.update_yaxes(autorange="reversed")
        fig_color = style_fig(fig_color)
        st.plotly_chart(fig_color, use_container_width=True)

# -----------------------------
# Tab 4: Adoption Search
# -----------------------------
with tab4:
    st.markdown('<div class="section-title">Featured Dogs</div>', unsafe_allow_html=True)
    st.caption("A sample of adoptable dogs with available images.")

    dogs_with_images = filtered_df[
        filtered_df["image_url"].notna()
        & filtered_df["image_url"].astype(str).str.startswith("http")
    ].head(6)

    cols = st.columns(3)

    for i, (_, row) in enumerate(dogs_with_images.iterrows()):
        with cols[i % 3]:
            image_url = html.escape(str(row.get("image_url", "")))
            breed = html.escape(str(row.get("breed", "Unknown")))
            city = html.escape(str(row.get("city", "Unknown")))
            shelter = html.escape(str(row.get("shelter_name", "Unknown")))
            gender = html.escape(str(row.get("gender", "Unknown")))
            body_type = html.escape(str(row.get("body_type", "Unknown")))

            st.markdown(
                f"""
                <div class="dog-card">
                    <img src="{image_url}" alt="Dog image">
                    <h4>{breed}</h4>
                    <p><strong>City:</strong> {city}</p>
                    <p><strong>Shelter:</strong> {shelter}</p>
                    <p><strong>Gender:</strong> {gender}</p>
                    <p><strong>Body Type:</strong> {body_type}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    display_columns = [
        "animal_id",
        "breed",
        "gender",
        "body_type",
        "age_group",
        "color",
        "city",
        "shelter_name",
        "shelter_tel",
        "open_date",
        "adoption_readiness",
        "image_url"
    ]

    existing_columns = [col for col in display_columns if col in filtered_df.columns]

    st.dataframe(
        filtered_df[existing_columns],
        use_container_width=True,
        hide_index=True
    )
