import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="NBA Analytics Dashboard", layout="wide")

st.title("NBA Analytics Dashboard")
st.write("Season-wise, Team-wise and Player-wise Analysis")
st.subheader("Data Loading")

games = pd.read_csv("games.csv")
players = pd.read_csv("players.csv")
teams = pd.read_csv("teams.csv")
ranking = pd.read_csv("ranking.csv")


st.sidebar.title("Filters")

# Season filter (if season column exists)
if "season" in games.columns:
    seasons = sorted(games["season"].unique())
    selected_season = st.sidebar.selectbox("Select Season", seasons)
else:
    selected_season = None

# Team filter
if "TEAM_NAME" in teams.columns:
    teams_list = sorted(teams["TEAM_NAME"].unique())
elif "team_name" in teams.columns:
    teams_list = sorted(teams["team_name"].unique())
else:
    teams_list = []

selected_team = st.sidebar.selectbox("Select Team", teams_list)

# Player filter
if "PLAYER_NAME" in players.columns:
    players_list = sorted(players["PLAYER_NAME"].unique())
elif "player_name" in players.columns:
    players_list = sorted(players["player_name"].unique())
else:
    players_list = []

selected_player = st.sidebar.selectbox("Select Player", players_list)


# Filter games by season
if selected_season is not None:
    games_filtered = games[games["season"] == selected_season]
else:
    games_filtered = games

# Filter player stats if available
# (skip if column names differ — we will adjust later)


st.subheader("Current Selections")
st.write("Season:", selected_season)
st.write("Team:", selected_team)
st.write("Player:", selected_player)


# Create total points column
if "HOME_TEAM_SCORE" in games.columns and "VISITOR_TEAM_SCORE" in games.columns:
    games["total_points"] = games["HOME_TEAM_SCORE"] + games["VISITOR_TEAM_SCORE"]
elif "home_score" in games.columns and "away_score" in games.columns:
    games["total_points"] = games["home_score"] + games["away_score"]


st.header("Season-wise Scoring Trend")

if "season" in games.columns:
    season_trend = games.groupby("season")["total_points"].mean().reset_index()

    fig_season = px.line(
        season_trend,
        x="season",
        y="total_points",
        markers=True,
        title="Average Total Points per Game by Season"
    )

    st.plotly_chart(fig_season, use_container_width=True)
else:
    st.write("Season column not found in games dataset.")


# Ensure total points column exists
if "total_points" not in games.columns:
    if "HOME_TEAM_SCORE" in games.columns and "VISITOR_TEAM_SCORE" in games.columns:
        games["total_points"] = games["HOME_TEAM_SCORE"] + games["VISITOR_TEAM_SCORE"]
    elif "home_score" in games.columns and "away_score" in games.columns:
        games["total_points"] = games["home_score"] + games["away_score"]


st.header("Game-wise Scoring Trend")

if "GAME_DATE" in games.columns:
    games_sorted = games.sort_values("GAME_DATE")
    x_axis = "GAME_DATE"
elif "date" in games.columns:
    games_sorted = games.sort_values("date")
    x_axis = "date"
else:
    games_sorted = games.reset_index()
    x_axis = "index"

fig_game = px.scatter(
    games_sorted,
    x=x_axis,
    y="total_points",
    title="Game-wise Total Points Over Time",
    trendline="lowess"
)

st.plotly_chart(fig_game, use_container_width=True)


st.header("Conference Comparison (East vs West)")

# Try to detect column names automatically
team_id_col = None
conf_col = None

for c in teams.columns:
    if c.lower() in ["team_id", "id"]:
        team_id_col = c
    if c.lower() in ["conference", "conf"]:
        conf_col = c

home_team_col = None
for c in games.columns:
    if "home" in c.lower() and "team" in c.lower():
        home_team_col = c

# Proceed only if found
if team_id_col and conf_col and home_team_col:

    games_conf = games.merge(
        teams[[team_id_col, conf_col]],
        left_on=home_team_col,
        right_on=team_id_col,
        how="left"
    )

    conf_points = games_conf.groupby(conf_col)["total_points"].mean().reset_index()

    fig_conf = px.bar(
        conf_points,
        x=conf_col,
        y="total_points",
        title="Average Total Points by Conference"
    )

    st.plotly_chart(fig_conf, use_container_width=True)

else:
    st.write("Conference or team id column not detected automatically.")


