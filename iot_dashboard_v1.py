
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="IoT Analytics", page_icon="📡", layout="wide")

# --- DATA PATH ---
DATA_PATH = "Cleaned_Master_Data.csv"

@st.cache_data
def load_data():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)

        # --- LOGIC FOR PIE CHART GROUPING ---
        # Keywords to identify conference dates
        date_keywords = ['SEP', 'DEC', 'JULY', 'NOV', '2025', '2024', 'DAY', 'CONF']

        def group_for_charts(cat):
            cat_str = str(cat).upper()
            # If it looks like a conference date, group it under 'Conference'
            if any(word in cat_str for word in date_keywords):
                return "Conference"
            # Keep 'Journal' or other clean categories as they are
            return str(cat).strip().capitalize()

        # Create a NEW column just for the charts
        df['Chart_Category'] = df['Category'].apply(group_for_charts)

        df['Year_Label'] = df['Year'].astype(str)
        return df
    return None

st.title("🎓 ICT Faculty Research Dashboard")
st.divider()

df = load_data()

if df is not None:
    with st.sidebar:
        st.header("Settings")
        faculty_list = ["All Faculty"] + sorted(df['Faculty_Member'].unique().tolist())
        selected_faculty = st.selectbox("Select Researcher", faculty_list)

    filtered_df = df.copy()
    if selected_faculty != "All Faculty":
        filtered_df = filtered_df[filtered_df['Faculty_Member'] == selected_faculty]

    # KPIs - Calculated using the cleaned chart category
    k1, k2, k3 = st.columns(3)
    k1.metric("Total Publications", len(filtered_df))
    k2.metric("Journals", len(filtered_df[filtered_df['Chart_Category'] == 'Journal']))
    k3.metric("Conferences", len(filtered_df[filtered_df['Chart_Category'] == 'Conference']))

    # Charts Section
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📊 Research Trend")
        # Use 'Chart_Category' here to keep the legend clean
        fig = px.bar(filtered_df, x="Year_Label", color="Chart_Category", 
                     barmode="group", template="plotly_white",
                     labels={"Chart_Category": "Type"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("💡 Composition")
        # Use 'Chart_Category' here so the pie chart doesn't show dates
        fig_pie = px.pie(filtered_df, names="Chart_Category", hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_pie, use_container_width=True)

    # Bibliography Section
    st.subheader("📑 Detailed Bibliography")
    st.markdown("_Note: The table below preserves the original specific dates/categories._")

    # Use the ORIGINAL 'Category' column here so dates are still visible
    st.dataframe(filtered_df[['Year', 'Category', 'Faculty_Member', 'Title']], 
                 use_container_width=True, hide_index=True)
else:
    st.error("File Not Found!")
