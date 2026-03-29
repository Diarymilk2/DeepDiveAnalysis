import pandas as pd
import streamlit as st
import plotly.express as px

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(page_title="🎬 Movie Dashboard", layout="wide")

# -----------------------------
# Load Data
# -----------------------------
data = pd.read_excel("movies.xlsx")

# Clean text columns
for col in ["Genre", "Country", "Language", "Director"]:
    data[col] = data[col].astype(str).str.strip()

# Numeric safety
data["Release_Year"] = pd.to_numeric(data["Release_Year"], errors="coerce")
data["IMDB_Rating"] = pd.to_numeric(data["IMDB_Rating"], errors="coerce")
data["Box_Office_USD"] = pd.to_numeric(data["Box_Office_USD"], errors="coerce")
data["Runtime_mins"] = pd.to_numeric(data["Runtime_mins"], errors="coerce")

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("🎯 Movie Filters")

selected_genre = st.sidebar.multiselect(
    "🎭 Select Genre",
    options=sorted(data["Genre"].dropna().unique()),
    default=sorted(data["Genre"].dropna().unique())
)

selected_country = st.sidebar.multiselect(
    "🌍 Select Country",
    options=sorted(data["Country"].dropna().unique()),
    default=sorted(data["Country"].dropna().unique())
)

# Scroll bar slider for year range
min_year = int(data["Release_Year"].min())
max_year = int(data["Release_Year"].max())

selected_year_range = st.sidebar.slider(
    "🎬 Select Release Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# -----------------------------
# Filter Data
# -----------------------------
filtered_data = data[
    (data["Genre"].isin(selected_genre)) &
    (data["Country"].isin(selected_country)) &
    (data["Release_Year"] >= selected_year_range[0]) &
    (data["Release_Year"] <= selected_year_range[1])
]

# -----------------------------
# Dashboard Title
# -----------------------------
st.title("🎬 Movie Analytics Dashboard")

# -----------------------------
# KPI Metrics
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("🎥 Total Movies", filtered_data["Movie_ID"].nunique())
col2.metric("⭐ Average Rating", round(filtered_data["IMDB_Rating"].mean(), 2))
col3.metric("💰 Total Box Office", f"${filtered_data['Box_Office_USD'].sum():,.0f}")
col4.metric("⏱️ Average Runtime", f"{round(filtered_data['Runtime_mins'].mean(), 1)} mins")

# -----------------------------
# Genre Distribution
# -----------------------------
st.subheader("🎭 Movies by Genre")
fig1 = px.bar(
    filtered_data.groupby("Genre")["Movie_ID"].count().reset_index(),
    x="Genre",
    y="Movie_ID",
    title="Number of Movies by Genre"
)
st.plotly_chart(fig1, width="stretch")

# -----------------------------
# IMDB Rating by Genre
# -----------------------------
st.subheader("⭐ Average IMDB Rating by Genre")
fig2 = px.bar(
    filtered_data.groupby("Genre")["IMDB_Rating"].mean().reset_index(),
    x="Genre",
    y="IMDB_Rating",
    title="Average IMDB Rating"
)
st.plotly_chart(fig2, width="stretch")

# -----------------------------
# Top 10 Highest Grossing Movies
# -----------------------------
st.subheader("💰 Top 10 Highest Grossing Movies")
top_movies = filtered_data.sort_values(
    by="Box_Office_USD",
    ascending=False
).head(10)

fig3 = px.bar(
    top_movies,
    x="Title",
    y="Box_Office_USD",
    title="Top Grossing Movies"
)
st.plotly_chart(fig3, width="stretch")

# -----------------------------
# Country Distribution
# -----------------------------
st.subheader("🌍 Movies by Country")
fig4 = px.treemap(
    filtered_data.groupby("Country")["Movie_ID"].count().reset_index(),
    path=["Country"],
    values="Movie_ID"
)
st.plotly_chart(fig4, width="stretch")

# -----------------------------
# Runtime vs Rating
# -----------------------------
st.subheader("🎥 Runtime vs IMDB Rating")
fig5 = px.scatter(
    filtered_data,
    x="Runtime_mins",
    y="IMDB_Rating",
    color="Genre",
    hover_data=["Title", "Release_Year"]
)
st.plotly_chart(fig5, width="stretch")