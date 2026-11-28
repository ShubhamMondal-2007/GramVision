import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="GramVision",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #081426;
    color: white;
}
[data-testid="stMetric"] {
    background-color: #14243A;
    padding: 18px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATA MANAGEMENT ----------------

DATA_FOLDER = "gramvision_data"
DATA_FILE = os.path.join(DATA_FOLDER, "villages.csv")

os.makedirs(DATA_FOLDER, exist_ok=True)

columns = [
    "Village", "District", "Water", "Roads",
    "Healthcare", "Education", "Sanitation",
    "Infrastructure"
]

sample_data = [
    ["Rampur", "Ludhiana", 80, 70, 65, 85, 75, 70],
    ["Shivpur", "Jalandhar", 40, 55, 35, 60, 45, 50],
    ["Anandpur", "Kapurthala", 90, 85, 80, 90, 88, 85],
    ["Sundarpur", "Hoshiarpur", 35, 40, 50, 45, 30, 40],
    ["Devgaon", "Phagwara", 65, 70, 60, 75, 70, 65]
]

if not os.path.exists(DATA_FILE):
    pd.DataFrame(sample_data, columns=columns).to_csv(
        DATA_FILE, index=False
    )


def load_data():
    df = pd.read_csv(DATA_FILE)
    indicators = columns[2:]
    df["RDI"] = df[indicators].mean(axis=1).round(2)
    return df


def save_data(df):
    df[columns].to_csv(DATA_FILE, index=False)


df = load_data()

# ---------------- SIDEBAR ----------------

st.sidebar.title("🌱 GramVision")
st.sidebar.caption("Village Development Intelligence")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Village Management",
        "RDI Calculator",
        "Village Comparison",
        "Priority Intelligence",
        "What-If Simulator"
    ]
)

st.sidebar.divider()
st.sidebar.caption("GramVision | Hackathon Prototype")
st.sidebar.caption("Demo data is illustrative.")

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("🌱 GramVision Dashboard")
    st.write("Turning Village Data into Development Decisions.")

    total = len(df)
    average = round(df["RDI"].mean(), 2)
    priority = len(df[df["RDI"] < 50])

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Villages", total)
    c2.metric("Average RDI", f"{average}/100")
    c3.metric("Priority Villages", priority)

    st.divider()

    st.subheader("Village Development Overview")

    fig = px.bar(
        df,
        x="Village",
        y="RDI",
        color="RDI",
        range_y=[0, 100],
        title="Rural Development Index by Village",
        color_continuous_scale="Greens"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Village Data")
    st.dataframe(df, use_container_width=True)

    st.info(
        "RDI is a proposed prototype score calculated as "
        "the average of six development indicators."
    )

# ---------------- VILLAGE MANAGEMENT ----------------

elif page == "Village Management":

    st.title("🏘️ Village Management")
    st.write("Add new villages and their development indicators.")

    with st.form("village_form"):

        village = st.text_input("Village Name")
        district = st.text_input("District")

        st.subheader("Development Indicators")

        c1, c2 = st.columns(2)

        with c1:
            water = st.slider("Drinking Water", 0, 100, 50)
            roads = st.slider("Roads", 0, 100, 50)
            healthcare = st.slider("Healthcare", 0, 100, 50)

        with c2:
            education = st.slider("Education", 0, 100, 50)
            sanitation = st.slider("Sanitation", 0, 100, 50)
            infrastructure = st.slider(
                "Infrastructure", 0, 100, 50
            )

        submitted = st.form_submit_button("Add Village")

        if submitted:

            if not village.strip() or not district.strip():
                st.error("Please enter both village and district.")

            elif df["Village"].str.lower().eq(
                village.strip().lower()
            ).any():
                st.error("This village already exists.")

            else:
                new_row = pd.DataFrame([[
                    village.strip(),
                    district.strip(),
                    water,
                    roads,
                    healthcare,
                    education,
                    sanitation,
                    infrastructure
                ]], columns=columns)

                updated = pd.concat(
                    [df[columns], new_row],
                    ignore_index=True
                )

                save_data(updated)

                st.success("Village added successfully!")
                st.rerun()

    st.divider()
    st.subheader("Existing Villages")
    st.dataframe(df, use_container_width=True)

    selected = st.selectbox(
        "Select a village to delete",
        ["None"] + df["Village"].tolist()
    )

    if st.button("Delete Selected Village"):

        if selected != "None":
            updated = df[df["Village"] != selected]
            save_data(updated)
            st.success("Village deleted.")
            st.rerun()

# ---------------- RDI CALCULATOR ----------------

elif page == "RDI Calculator":

    st.title("📊 Rural Development Index")
    st.write("Calculate a village's development score.")

    village = st.selectbox("Select Village", df["Village"])

    row = df[df["Village"] == village].iloc[0]

    indicators = columns[2:]

    scores = {
        indicator: row[indicator]
        for indicator in indicators
    }

    st.subheader(village)

    for indicator, score in scores.items():
        st.write(f"**{indicator}: {score}/100**")
        st.progress(int(score))

    st.divider()

    st.metric("Rural Development Index", f"{row['RDI']}/100")

    if row["RDI"] < 40:
        st.error("Critical development level")
    elif row["RDI"] < 60:
        st.warning("Needs development attention")
    else:
        st.success("Relatively better development level")

# ---------------- VILLAGE COMPARISON ----------------

elif page == "Village Comparison":

    st.title("⚖️ Village Comparison")
    st.write("Compare development indicators between villages.")

    selected = st.multiselect(
        "Choose villages",
        df["Village"].tolist(),
        default=df["Village"].tolist()[:2]
    )

    if selected:

        comparison = df[df["Village"].isin(selected)]

        fig = px.bar(
            comparison,
            x="Village",
            y="RDI",
            color="Village",
            range_y=[0, 100],
            title="RDI Comparison"
        )

        st.plotly_chart(fig, use_container_width=True)

        indicators = columns[2:]

        melted = comparison.melt(
            id_vars="Village",
            value_vars=indicators,
            var_name="Indicator",
            value_name="Score"
        )

        fig2 = px.bar(
            melted,
            x="Indicator",
            y="Score",
            color="Village",
            barmode="group",
            range_y=[0, 100],
            title="Indicator-wise Comparison"
        )

        st.plotly_chart(fig2, use_container_width=True)

    else:
        st.warning("Select at least one village.")

# ---------------- PRIORITY INTELLIGENCE ----------------

elif page == "Priority Intelligence":

    st.title("🚨 Priority Intelligence")

    st.write(
        "Identify villages with the lowest development scores."
    )

    priority_df = df.sort_values("RDI", ascending=True)

    st.subheader("Development Priority Ranking")

    st.dataframe(
        priority_df[["Village", "District", "RDI"]],
        use_container_width=True
    )

    for _, row in priority_df.iterrows():

        if row["RDI"] < 50:

            weak_area = min(
                columns[2:],
                key=lambda x: row[x]
            )

            st.warning(
                f"{row['Village']}: Needs attention. "
                f"Weakest indicator: {weak_area} "
                f"({row[weak_area]}/100)."
            )

        else:
            st.success(
                f"{row['Village']}: RDI is {row['RDI']}/100."
            )

# ---------------- WHAT-IF SIMULATOR ----------------

elif page == "What-If Simulator":

    st.title("🔮 What-If Development Simulator")

    st.write(
        "Explore how improving a development indicator "
        "changes the proposed RDI score."
    )

    village = st.selectbox("Select Village", df["Village"])

    row = df[df["Village"] == village].iloc[0]

    indicator = st.selectbox(
        "Select indicator to improve",
        columns[2:]
    )

    current = int(row[indicator])

    st.write(f"Current {indicator} score: {current}/100")

    new_score = st.slider(
        "Set proposed new score",
        0, 100, current
    )

    current_rdi = row["RDI"]

    new_rdi = (
        current_rdi - current / 6 + new_score / 6
    )

    c1, c2 = st.columns(2)

    c1.metric("Current RDI", round(current_rdi, 2))
    c2.metric(
        "Scenario RDI",
        round(new_rdi, 2),
        delta=round(new_rdi - current_rdi, 2)
    )

    st.info(
        "This is a mathematical scenario simulation, "
        "not a prediction of actual development outcomes."
    )

st.sidebar.divider()
st.sidebar.caption("Built for TECH4SOCIETY 2026")