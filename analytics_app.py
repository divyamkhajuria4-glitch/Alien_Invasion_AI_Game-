import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Set page config
st.set_page_config(page_title="Alien Invasion AI Analytics", layout="wide")

# File path checks
csv_path = "game_analytics.csv"

def load_data():
    """Loads historical game run logs or generates simulated default mock data."""
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            # Ensure dates are parsed
            df['Date'] = pd.to_datetime(df['Date'])
            return df
        except Exception as e:
            st.error(f"Error loading CSV file: {e}")
            
    # Mock data fallback to showcase dashboard immediately
    st.warning("No live analytics log found yet. Displaying sample pilot logs.")
    mock_data = {
        "Date": pd.to_datetime(["2026-06-11", "2026-06-12", "2026-06-13", "2026-06-14", "2026-06-15", "2026-06-15"]),
        "Profile": ["Pilot 1", "Pilot 1", "Pilot 2", "Pilot 1", "Pilot 2", "Pilot 3"],
        "Score": [1500, 3200, 2400, 4800, 5200, 800],
        "Accuracy": [0.35, 0.52, 0.44, 0.65, 0.72, 0.20],
        "Kills": [30, 64, 48, 96, 104, 16],
        "SurvivalTime": [75.0, 150.0, 110.0, 210.0, 240.0, 45.0]
    }
    return pd.DataFrame(mock_data)

df = load_data()

# Sidebar Navigation Pages
st.sidebar.title("🛸 NAVIGATION")
page = st.sidebar.radio("Go to:", ["Overview", "AI Metrics", "Player Stats", "Leaderboard"])

# Global Title
st.title("👽 ALIEN INVASION ANALYTICS")
st.markdown("---")

if page == "Overview":
    st.header("Overview Dashboard")
    
    # KPI cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Missions Flown", len(df))
    with col2:
        st.metric("Total Alien Kills", int(df['Kills'].sum()))
    with col3:
        st.metric("All-Time High Score", f"{int(df['Score'].max()):,}")
    with col4:
        st.metric("Average Accuracy", f"{df['Accuracy'].mean()*100:.1f}%")
        
    st.markdown("### Recent Flights & Scores")
    fig_line = px.line(df, x="Date", y="Score", color="Profile", title="Score Growth Trends", markers=True)
    fig_line.update_layout(template="plotly_dark")
    st.plotly_chart(fig_line, use_container_width=True)

elif page == "AI Metrics":
    st.header("Adaptive AI metrics")
    st.write("Analyzes how player accuracy correlates with survival limits and dynamic difficulty scaling.")
    
    col1, col2 = st.columns(2)
    with col1:
        # Scatter correlation
        fig_scatter = px.scatter(df, x="Accuracy", y="SurvivalTime", color="Profile", size="Score",
                                 title="Survival Time vs. Bullet Accuracy (Size = Score)",
                                 labels={"Accuracy": "Accuracy (%)", "SurvivalTime": "Survival Time (s)"})
        fig_scatter.update_layout(template="plotly_dark")
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    with col2:
        # Histogram of kills
        fig_hist = px.histogram(df, x="Kills", color="Profile", marginal="rug",
                                title="Distribution of Alien Kills per Run")
        fig_hist.update_layout(template="plotly_dark")
        st.plotly_chart(fig_hist, use_container_width=True)

elif page == "Player Stats":
    st.header("Player Performance History")
    st.write("Detailed flight statistics across active pilot profiles.")
    
    # Selection filter
    profile_list = ["All"] + list(df['Profile'].unique())
    selected_profile = st.selectbox("Select Pilot Profile:", profile_list)
    
    filtered_df = df if selected_profile == "All" else df[df['Profile'] == selected_profile]
    
    # Render table
    st.dataframe(filtered_df.sort_values(by="Date", ascending=False), use_container_width=True)
    
    # Bar chart for profile comparatives
    fig_bar = px.bar(filtered_df, x="Date", y="Kills", color="Score",
                     title="Kills and Scores over Time",
                     labels={"Kills": "Alien Kills", "Date": "Mission Date"})
    fig_bar.update_layout(template="plotly_dark")
    st.plotly_chart(fig_bar, use_container_width=True)

elif page == "Leaderboard":
    st.header("🏆 PILOT LEADERBOARD")
    st.write("Top ranking pilots sorted by all-time high score.")
    
    # Aggregation
    leader_df = df.groupby("Profile").agg(
        High_Score=("Score", "max"),
        Total_Kills=("Kills", "sum"),
        Max_Survival=("SurvivalTime", "max"),
        Avg_Accuracy=("Accuracy", lambda x: f"{x.mean()*100:.1f}%"),
        Missions_Flown=("Score", "count")
    ).reset_index().sort_values(by="High_Score", ascending=False)
    
    # Rank indices
    leader_df.index = range(1, len(leader_df) + 1)
    leader_df.index.name = "Rank"
    
    st.table(leader_df)
    
    # Plotly donut chart of total kills
    fig_pie = px.pie(leader_df, values="Total_Kills", names="Profile", hole=0.4,
                     title="Distribution of Total Alien Kills by Pilot")
    fig_pie.update_layout(template="plotly_dark")
    st.plotly_chart(fig_pie, use_container_width=True)
