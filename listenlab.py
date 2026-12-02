import altair as alt
import pandas as pd
import streamlit as st

from history import demo_history, monthly, rankings, read_history

st.set_page_config(page_title="ListenLab", page_icon="🎧", layout="wide")


def timeline(frame, window):
    data = monthly(frame, window)
    data["month_label"] = data["month"].dt.strftime("%B %Y")
    return (
        alt.Chart(data)
        .mark_area(line={"color": "#226c5b", "strokeWidth": 2.5}, color="#d5ebe3")
        .encode(
            x=alt.X("month:T", title=None, scale=alt.Scale(type="utc"),
                    axis=alt.Axis(format="%b %Y", labelOverlap="greedy")),
            y=alt.Y("minutes:Q", title="Minutes listened"),
            tooltip=[alt.Tooltip("month_label:N", title="Month"),
                     alt.Tooltip("minutes:Q", title="Minutes", format=",.1f")],
        )
        .properties(height=240)
    )


def ranked_bars(frame, fields):
    data = rankings(frame, fields)
    data["label"] = data["artist"] if len(fields) == 1 else data["track"] + " — " + data["artist"]
    return (
        alt.Chart(data)
        .mark_bar(color="#226c5b", cornerRadiusEnd=4)
        .encode(
            y=alt.Y("label:N", title=None, sort=data["label"].tolist(), axis=alt.Axis(labelLimit=230, labelOverlap=False)),
            x=alt.X("minutes:Q", title="Minutes listened"),
            tooltip=[alt.Tooltip(field + ":N", title=field.title()) for field in fields]
            + [alt.Tooltip("minutes:Q", title="Minutes", format=",.1f")],
        )
        .properties(height=265)
    )


st.title("ListenLab")
st.caption("Explore your Spotify listening history, one month at a time.")
with st.sidebar:
    source = st.radio("Data source", ["Fictional demo", "My Spotify export"])
    if source == "Fictional demo":
        history = demo_history()
    else:
        files = st.file_uploader(
            "Extended Streaming History audio JSON", type="json", accept_multiple_files=True
        )
        if not files:
            st.info("Choose one or more audio JSON files to get started.")
            st.stop()
        if sum(file.size for file in files) > 500_000_000:
            st.error("Choose files totaling 500 MB or less.")
            st.stop()
        frames = []
        for file in files:
            try:
                file.seek(0)
                frames.append(read_history(file))
            except ValueError as error:
                st.warning(f"{file.name}: {error}")
        if not frames:
            st.stop()
        history = pd.concat(frames, ignore_index=True)
    years = sorted(history["timestamp"].dt.year.unique().tolist(), reverse=True)
    year = st.selectbox("Year", ["All years", *years])
    st.caption("Months and years use UTC.")

visible = history if year == "All years" else history[history["timestamp"].dt.year == year]
if source == "Fictional demo":
    st.caption("Fictional demo · 2023–2025")

hours, artists, tracks = st.columns(3)
hours.metric("Hours listened", f"{visible['minutes'].sum() / 60:,.1f}")
artists.metric("Artists", f"{visible['artist'].nunique():,}")
tracks.metric("Tracks", f"{len(visible[['artist', 'track']].drop_duplicates()):,}")

st.subheader("Listening over time")
st.altair_chart(timeline(visible, visible), width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("Top artists")
    st.altair_chart(ranked_bars(visible, ["artist"]), width="stretch")
with right:
    st.subheader("Top tracks")
    st.altair_chart(ranked_bars(visible, ["artist", "track"]), width="stretch")

st.subheader("Follow a track")
artist_column, track_column = st.columns(2)
with artist_column:
    artist = st.selectbox("Artist", sorted(visible["artist"].unique()))
artist_rows = visible[visible["artist"] == artist]
with track_column:
    track = st.selectbox("Track", sorted(artist_rows["track"].unique()), key=f"track-{artist}")
st.altair_chart(timeline(artist_rows[artist_rows["track"] == track], visible), width="stretch")
