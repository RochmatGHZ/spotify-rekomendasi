import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity


# =========================
# LOAD DATA
# =========================

df = pd.read_excel('data/spotifysongs.xlsx')


# =========================
# CLEANING
# =========================

spotify_df = df.dropna()

spotify_df = spotify_df.drop_duplicates(
    subset=['track_name', 'track_artist']
)


# =========================
# DATE & DURATION
# =========================

spotify_df['track_album_release_date'] = pd.to_datetime(
    spotify_df['track_album_release_date'],
    errors='coerce'
)

spotify_df['release_year'] = (
    spotify_df['track_album_release_date']
    .dt.year
)

spotify_df['duration_min'] = (
    spotify_df['duration_ms'] / 60000
).round(2)


# =========================
# FEATURES
# =========================

features = [
    'danceability',
    'energy',
    'key',
    'loudness',
    'mode',
    'speechiness',
    'acousticness',
    'instrumentalness',
    'liveness',
    'valence',
    'tempo',
    'track_popularity'
]


# =========================
# FEATURE MATRIX
# =========================

X = spotify_df[features]


# =========================
# SCALING
# =========================

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)


# =========================
# COSINE SIMILARITY
# =========================

similarity = cosine_similarity(X_scaled)


# =========================
# RECOMMEND FUNCTION
# =========================

def recommend(song_name, top_n=10):

    song = spotify_df[
        spotify_df['track_name'] == song_name
    ]

    if song.empty:
        return "Song not found"

    song_index = song.index[0]

    song_genre = song['playlist_genre'].values[0]

    similarity_scores = list(
        enumerate(similarity[song_index])
    )

    sorted_scores = sorted(
        similarity_scores,
        key=lambda x: x[1],
        reverse=True
    )

    recommendations = []

    for i in sorted_scores[1:]:

        idx = i[0]
        sim_score = i[1]

        recommended_song = spotify_df.iloc[idx]

        if recommended_song['playlist_genre'] == song_genre:

            recommendations.append([
                recommended_song['track_name'],
                recommended_song['track_artist'],
                recommended_song['playlist_genre'],
                recommended_song['track_popularity'],
                round(sim_score, 3)
            ])

        if len(recommendations) >= top_n:
            break

    recommendation_df = pd.DataFrame(
        recommendations,
        columns=[
            'track_name',
            'track_artist',
            'playlist_genre',
            'track_popularity',
            'similarity_score'
        ]
    )

    return recommendation_df