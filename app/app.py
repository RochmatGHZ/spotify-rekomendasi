import streamlit as st
import plotly.graph_objects as go

from recommender import recommend
from recommender import spotify_df

from rapidfuzz import process

from st_aggrid import AgGrid
from st_aggrid import GridOptionsBuilder


# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Spotify Recommendation System",
    page_icon="🎵",
    layout="wide"
)


# =========================
# CUSTOM CSS
# =========================

st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp {
    background-color: #0E1117;
    color: white;
}

/* TITLE */
h1, h2, h3 {
    color: #1DB954;
}

/* BUTTON */
.stButton>button {
    background-color: #1DB954;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

/* BUTTON HOVER */
.stButton>button:hover {
    background-color: #1ed760;
    color: white;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background-color: #121212;
}

/* METRIC CARD */
div[data-testid="metric-container"] {
    background-color: #181818;
    border: 1px solid #1DB954;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# =========================
# FUZZY SEARCH
# =========================

def search_song(song_name):

    song_list = spotify_df[
        'track_name'
    ].astype(str).tolist()

    match = process.extractOne(
        song_name,
        song_list
    )

    if match:
        return match[0]

    return None


# =========================
# SIDEBAR NAVIGATION
# =========================

st.sidebar.title("🎵 Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Home",
        "Recommend Songs",
        "Song Analysis",
        "Music Explorer",
        "About"
    ]
)


# =========================
# HOME PAGE
# =========================

if page == "Home":

    st.title("🎵 Spotify Recommendation System")

    st.markdown("""
    ### Content-Based Filtering Music Recommendation

    This project recommends songs based on:
    - danceability
    - energy
    - tempo
    - valence
    - popularity
    - and other Spotify audio features
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Songs",
            len(spotify_df)
        )

    with col2:
        st.metric(
            "Total Artists",
            spotify_df['track_artist'].nunique()
        )

    with col3:
        st.metric(
            "Genres",
            spotify_df['playlist_genre'].nunique()
        )

    st.image(
        "https://storage.googleapis.com/pr-newsroom-wp/1/2018/11/Spotify_Logo_RGB_Green.png",
        width=300
    )


# =========================
# RECOMMEND PAGE
# =========================

elif page == "Recommend Songs":

    st.title("🎧 Music Recommendation")

    song_input = st.text_input(
        "Enter song name"
    )

    if st.button("Recommend"):

        if song_input:

            matched_song = search_song(song_input)

            if matched_song:

                recommendations = recommend(
                    matched_song
                )

                st.success(
                    f"Top recommendations for: {matched_song}"
                )

                for i, row in recommendations.iterrows():

                    st.markdown(f"""
                    ### 🎵 {row['track_name']}

                    **Artist:** {row['track_artist']}  
                    **Genre:** {row['playlist_genre']}  
                    **Popularity:** {row['track_popularity']}  
                    **Similarity Score:** {row['similarity_score']}
                    """)

                    st.progress(
                        float(row['similarity_score'])
                    )

            else:

                st.error("Song not found")


# =========================
# SONG ANALYSIS PAGE
# =========================

elif page == "Song Analysis":

    st.title("🎼 Song Analysis")

    song_input = st.text_input(
        "Enter song name for analysis"
    )

    if song_input:

        matched_song = search_song(song_input)

        if matched_song:

            st.success(
                f"Showing analysis for: {matched_song}"
            )

            song_data = spotify_df[
                spotify_df['track_name']
                == matched_song
            ].iloc[0]

            st.subheader("🎵 Song Information")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Artist",
                    song_data['track_artist']
                )

            with col2:
                st.metric(
                    "Genre",
                    song_data['playlist_genre']
                )

            with col3:
                st.metric(
                    "Popularity",
                    int(song_data['track_popularity'])
                )

            audio_features = [
                'danceability',
                'energy',
                'speechiness',
                'acousticness',
                'instrumentalness',
                'liveness',
                'valence'
            ]

            values = [
                song_data[feature]
                for feature in audio_features
            ]

            fig = go.Figure()

            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=audio_features,
                fill='toself'
            ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )
                ),
                showlegend=False,
                title="Audio Features Radar Chart"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.error("Song not found")


# =========================
# MUSIC EXPLORER PAGE
# =========================

elif page == "Music Explorer":

    st.title("🎵 Music Explorer")

    st.write(
        "Explore Spotify songs using filters and search."
    )

    # =========================
    # FILTERS
    # =========================

    genre_options = sorted(
        spotify_df['playlist_genre']
        .dropna()
        .unique()
    )

    selected_genre = st.segmented_control(
        "🎵 Genre",
        options=['All'] + list(genre_options),
        default='All'
    )

    subgenre_options = sorted(
        spotify_df['playlist_subgenre']
        .dropna()
        .unique()
    )

    selected_subgenre = st.pills(
        "🎧 Subgenre",
        options=subgenre_options,
        selection_mode="multi"
    )

    col1, col2 = st.columns(2)

    with col1:

        artist_input = st.text_input(
            "Search Artist"
        )

    with col2:

        song_input = st.text_input(
            "Search Song"
        )

    col1, col2 = st.columns(2)

    with col1:

        popularity_range = st.slider(
            "Popularity Range",
            0,
            100,
            (40, 100)
        )

        danceability_range = st.slider(
            "Danceability Range",
            0.0,
            1.0,
            (0.3, 1.0)
        )

        energy_range = st.slider(
            "Energy Range",
            0.0,
            1.0,
            (0.3, 1.0)
        )

    with col2:

        valence_range = st.slider(
            "Valence Range",
            0.0,
            1.0,
            (0.2, 1.0)
        )

        duration_range = st.slider(
            "⏱ Duration (Minutes)",
            float(spotify_df['duration_min'].min()),
            float(spotify_df['duration_min'].max()),
            (2.0, 5.0)
        )

        year_range = st.slider(
            "📅 Release Year",
            int(spotify_df['release_year'].min()),
            int(spotify_df['release_year'].max()),
            (
                2010,
                int(spotify_df['release_year'].max())
            )
        )

    # =========================
    # FILTERING
    # =========================

    filtered_df = spotify_df.copy()

    if selected_genre != 'All':

        filtered_df = filtered_df[
            filtered_df['playlist_genre']
            == selected_genre
        ]

    if selected_subgenre:

        filtered_df = filtered_df[
            filtered_df['playlist_subgenre']
            .isin(selected_subgenre)
        ]

    if artist_input:

        filtered_df = filtered_df[
            filtered_df['track_artist']
            .str.contains(
                artist_input,
                case=False,
                na=False
            )
        ]

    if song_input:

        filtered_df = filtered_df[
            filtered_df['track_name']
            .str.contains(
                song_input,
                case=False,
                na=False
            )
        ]

    filtered_df = filtered_df[
        (
            filtered_df['track_popularity']
            >= popularity_range[0]
        )
        &
        (
            filtered_df['track_popularity']
            <= popularity_range[1]
        )
    ]

    filtered_df = filtered_df[
        (
            filtered_df['danceability']
            >= danceability_range[0]
        )
        &
        (
            filtered_df['danceability']
            <= danceability_range[1]
        )
    ]

    filtered_df = filtered_df[
        (
            filtered_df['energy']
            >= energy_range[0]
        )
        &
        (
            filtered_df['energy']
            <= energy_range[1]
        )
    ]

    filtered_df = filtered_df[
        (
            filtered_df['valence']
            >= valence_range[0]
        )
        &
        (
            filtered_df['valence']
            <= valence_range[1]
        )
    ]

    filtered_df = filtered_df[
        (
            filtered_df['duration_min']
            >= duration_range[0]
        )
        &
        (
            filtered_df['duration_min']
            <= duration_range[1]
        )
    ]

    filtered_df = filtered_df[
        (
            filtered_df['release_year']
            >= year_range[0]
        )
        &
        (
            filtered_df['release_year']
            <= year_range[1]
        )
    ]

    # =========================
    # RESULT STATS
    # =========================

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Songs Found",
            len(filtered_df)
        )

    with col2:
        st.metric(
            "Artists",
            filtered_df['track_artist'].nunique()
        )

    with col3:
        st.metric(
            "Genres",
            filtered_df['playlist_genre'].nunique()
        )

    # =========================
    # TABLE
    # =========================

    display_columns = [
        'track_name',
        'track_artist',
        'track_album_name',
        'playlist_genre',
        'playlist_subgenre',
        'release_year',
        'duration_min',
        'track_popularity',
        'danceability',
        'energy',
        'valence',
        'tempo',
        'speechiness',
        'acousticness',
        'instrumentalness',
        'liveness'
    ]

    table_df = filtered_df[
        display_columns
    ]

    gb = GridOptionsBuilder.from_dataframe(
        table_df
    )

    gb.configure_pagination(
        paginationAutoPageSize=True
    )

    gb.configure_default_column(
        filter=True,
        sortable=True,
        resizable=True
    )

    gridOptions = gb.build()

    AgGrid(
        table_df,
        gridOptions=gridOptions,
        height=500,
        fit_columns_on_grid_load=True
    )


# =========================
# ABOUT PAGE
# =========================

elif page == "About":

    st.title("📘 About Project")

    st.markdown("""
    ## Spotify Recommendation System

    ### Tech Stack
    - Python
    - Streamlit
    - Scikit-Learn
    - Pandas
    - Plotly
    - AgGrid

    ### Machine Learning
    - Content-Based Filtering
    - Cosine Similarity
    - Feature Scaling

    ### Features
    - Music Recommendation
    - Song Analysis
    - Music Explorer
    - Fuzzy Search
    - Interactive Table

    ### Developer
    Built using Streamlit and Machine Learning.
    """)