import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------
# PAGE SETUP
# ---------------------------
st.set_page_config(page_title="NBA Analytics Dashboard", layout="wide")
st.title("🏀 NBA Analytics Dashboard")
st.write("Interactive dashboard for seasons, teams, players and rankings.")

# ---------------------------
# LOAD DATA
# ---------------------------
games = pd.read_csv("games.csv")
players = pd.read_csv("players.csv")
teams = pd.read_csv("teams.csv")
ranking = pd.read_csv("ranking.csv")

# ---------------------------
# CONVERT DATE COLUMN
# ---------------------------
if "GAME_DATE_EST" in games.columns:
    games["GAME_DATE_EST"] = pd.to_datetime(games["GAME_DATE_EST"])
elif "date" in games.columns:
    games["date"] = pd.to_datetime(games["date"])

# ---------------------------
# CREATE TOTAL POINTS (AUTO-DETECT)
# ---------------------------
home_col = None
away_col = None

for c in games.columns:
    cl = c.lower()
    if ("home" in cl) and ("pts" in cl or "score" in cl):
        home_col = c
    if ("away" in cl or "visitor" in cl) and ("pts" in cl or "score" in cl):
        away_col = c

if home_col and away_col:
    games["total_points"] = games[home_col] + games[away_col]
else:
    st.error("Could not detect score columns.")
    st.stop()

# ---------------------------
# SIDEBAR FILTERS
# ---------------------------
st.sidebar.title("Filters")

# Season filter for games and ranking
season_col = None
for c in games.columns:
    if "season" in c.lower():
        season_col = c

if season_col:
    seasons = sorted(games[season_col].unique())
    selected_season = st.sidebar.selectbox("Select Season", seasons)
    games_filtered = games[games[season_col] == selected_season]
else:
    selected_season = None
    games_filtered = games.copy()

# Team filter
team_name_col = None
for c in teams.columns:
    if "team" in c.lower() and "name" in c.lower():
        team_name_col = c

if team_name_col:
    team_list = sorted(teams[team_name_col].unique())
    selected_team = st.sidebar.selectbox("Select Team", team_list)
else:
    selected_team = None

# Player filter
player_name_col = None
for c in players.columns:
    if "name" in c.lower():
        player_name_col = c

if player_name_col:
    player_list = sorted(players[player_name_col].unique())
    selected_player = st.sidebar.selectbox("Select Player", player_list)
else:
    selected_player = None

# ---------------------------
# FILTER DATASETS USING FILTERS
# ---------------------------

# Filter ranking table for season and player
ranking_filtered = ranking.copy()

if season_col and season_col in ranking.columns:
    ranking_filtered = ranking_filtered[ranking_filtered[season_col] == selected_season]

if "PLAYER_NAME" in ranking.columns and selected_player:
    ranking_filtered = ranking_filtered[ranking_filtered["PLAYER_NAME"] == selected_player]

# ---------------------------
# CURRENT SELECTIONS
# ---------------------------
st.subheader("Current Selection")
st.write("Season:", selected_season)
st.write("Team:", selected_team)
st.write("Player:", selected_player)

st.markdown("---")

# ---------------------------
# CHART 1 – SEASON-WISE TREND (FILTERED)
# ---------------------------
st.header("📈 Season-wise Scoring Trend")

if season_col:
    season_trend = games.groupby(season_col)["total_points"].mean().reset_index()

    fig1 = px.line(
        season_trend,
        x=season_col,
        y="total_points",
        title="Average Total Points Per Season",
        markers=True
    )
    st.plotly_chart(fig1, use_container_width=True)

# ---------------------------
# CHART 2 – GAME-WISE TREND (FILTERED)
# ---------------------------
st.header("📊 Game-wise Scoring Trend")

if "GAME_DATE_EST" in games_filtered.columns:
    date_col = "GAME_DATE_EST"
elif "date" in games_filtered.columns:
    date_col = "date"
else:
    date_col = None

if date_col:
    games_sorted = games_filtered.sort_values(date_col)

    fig2 = px.scatter(
        games_sorted,
        x=date_col,
        y="total_points",
        title=f"Game-wise Total Points — Season {selected_season}"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ---------------------------
# CHART 3 – HOME VS AWAY PERFORMANCE (FILTERED)
# ---------------------------
st.header("🏠 Home vs 🛫 Away Performance")

home_wins = (games_filtered[home_col] > games_filtered[away_col]).sum()
away_wins = (games_filtered[home_col] < games_filtered[away_col]).sum()

fig3 = px.pie(
    names=["Home Wins", "Away Wins"],
    values=[home_wins, away_wins],
    title=f"Home vs Away — Season {selected_season}"
)
st.plotly_chart(fig3, use_container_width=True)

# ---------------------------
# CHART 4 – PLAYER PERFORMANCE (FULLY FILTERED)
# ---------------------------
st.header("⭐ Player Scoring Overview")

if len(ranking_filtered) > 0:
    if "PTS" in ranking_filtered.columns and "PLAYER_NAME" in ranking_filtered.columns:
        player_pts = ranking_filtered.groupby("PLAYER_NAME")["PTS"].mean().reset_index()

        fig4 = px.bar(
            player_pts.sort_values("PTS", ascending=False).head(10),
            x="PLAYER_NAME",
            y="PTS",
            title=f"Top Players — Season {selected_season}"
        )
        st.plotly_chart(fig4, use_container_width=True)

# ---------------------------
# PLAYER DETAILS CARD
# ---------------------------
st.header("📌 Selected Player Details")

if selected_player and len(ranking_filtered) > 0 and "PTS" in ranking_filtered.columns:
    pp = ranking_filtered.groupby("PLAYER_NAME")[["PTS"]].mean().reset_index()
    st.metric(label="Average Points", value=round(float(pp.iloc[0]["PTS"]), 2))
else:
    st.info("Select a player to view details.")

# ---------------------------
# INSIGHTS
# ---------------------------
st.subheader("🧠 Key Insights")
st.write("""
• Selecting different seasons updates all charts  
• Selecting a player changes player statistics dynamically  
• Home teams typically win more than away teams  
• Game-wise trend reveals high-scoring outliers  
""")
