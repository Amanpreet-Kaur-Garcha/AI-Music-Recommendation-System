import os
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
from sklearn.feature_extraction.text import TfidfVectorizer

# APP SETUP

app = Flask(__name__)
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')


def read_songs():
    """Read all songs from CSV"""
    return pd.read_csv(os.path.join(DATA_DIR, 'songs.csv'))

# AI RECOMMENDATION ENGINE

def mood_recommend(mood, genre=None, energy_level=None, n=12):
    songs = read_songs()

    # Define which moods are compatible with each other
    compatible_moods = {
        'Happy':       ['Happy', 'Energetic'],
        'Sad':         ['Sad', 'Melancholic'],
        'Energetic':   ['Energetic', 'Happy'],
        'Calm':        ['Calm', 'Romantic'],
        'Romantic':    ['Romantic', 'Calm', 'Melancholic'],
        'Melancholic': ['Melancholic', 'Sad']
    }

    # Audio feature profiles for each mood
    mood_profiles = {
        'Happy':       {'tempo': 0.6, 'energy': 0.7, 'danceability': 0.7, 'valence': 0.9},
        'Sad':         {'tempo': 0.4, 'energy': 0.3, 'danceability': 0.3, 'valence': 0.2},
        'Energetic':   {'tempo': 0.8, 'energy': 0.9, 'danceability': 0.6, 'valence': 0.5},
        'Calm':        {'tempo': 0.4, 'energy': 0.2, 'danceability': 0.3, 'valence': 0.5},
        'Romantic':    {'tempo': 0.5, 'energy': 0.4, 'danceability': 0.5, 'valence': 0.7},
        'Melancholic': {'tempo': 0.5, 'energy': 0.4, 'danceability': 0.3, 'valence': 0.2}
    }

    if mood not in mood_profiles:
        mood = 'Happy'

    profile = mood_profiles[mood]

    # Override energy if user specified
    if energy_level is not None:
        profile['energy'] = energy_level
        profile['tempo'] = 0.3 + (energy_level * 0.5)

    # STEP 1: Filter by genre first
    if genre and genre != 'All':
        songs = songs[songs['genre'] == genre]

    if len(songs) == 0:
        songs = read_songs()

    # STEP 2: Filter by compatible moods (STRICT - no opposite moods allowed)
    allowed_moods = compatible_moods.get(mood, [mood])
    mood_filtered = songs[songs['mood'].isin(allowed_moods)]

    # If not enough songs after mood filter, use all songs but give mood bonus
    if len(mood_filtered) >= n:
        songs = mood_filtered
    elif len(mood_filtered) > 0:
        # Use mood-filtered songs first, fill rest from compatible songs
        songs = mood_filtered

    # STEP 3: Rank by audio feature distance (Euclidean Distance)
    target = np.array([
        profile['tempo'], profile['energy'],
        profile['danceability'], profile['valence']
    ])

    features = songs[['tempo', 'energy', 'danceability', 'valence']].values
    distances = np.linalg.norm(features - target, axis=1)
    scores = 1 / (1 + distances)

    # STEP 4: Bonus for exact mood match
    songs_copy = songs.copy()
    mood_bonus = songs_copy['mood'].apply(lambda m: 0.3 if m == mood else 0.0)
    songs_copy['score'] = scores + mood_bonus.values
    songs_copy['match_percent'] = ((songs_copy['score'] / songs_copy['score'].max()) * 100).round(1)

    return songs_copy.sort_values('score', ascending=False).head(n)


def content_based_recommend(song_ids, n=12):
    """
    ALGORITHM 2: Content-Based Filtering
    --------------------------------------
    Uses TF-IDF on text features (genre, mood, artist)
    + Cosine Similarity on audio features (tempo, energy, danceability, valence)
    to find songs similar to the user's selected favorites.
    """
    songs = read_songs()

    if not song_ids:
        return pd.DataFrame()

    # Text features
    songs['text_features'] = songs['genre'] + ' ' + songs['mood'] + ' ' + songs['artist']
    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(songs['text_features'])

    # Audio features
    audio = songs[['tempo', 'energy', 'danceability', 'valence']].values
    scaler = MinMaxScaler()
    audio_scaled = scaler.fit_transform(audio)

    # Combined similarity
    text_sim = cosine_similarity(tfidf_matrix)
    audio_sim = cosine_similarity(audio_scaled)
    combined_sim = 0.4 * text_sim + 0.6 * audio_sim

    # Average similarity to selected songs
    selected_indices = songs[songs['id'].isin(song_ids)].index.tolist()
    scores = np.zeros(len(songs))

    for idx in selected_indices:
        scores += combined_sim[idx]
    scores /= max(len(selected_indices), 1)

    # Exclude selected songs themselves
    for idx in selected_indices:
        scores[idx] = -1

    songs_copy = songs.copy()
    songs_copy['score'] = scores
    songs_copy['match_percent'] = (scores * 100).round(1)

    return songs_copy[songs_copy['score'] > 0].sort_values('score', ascending=False).head(n)


def hybrid_recommend(mood, genre=None, energy_level=None, liked_ids=None, n=12):
    """
    ALGORITHM 3: Hybrid Recommendation
    ------------------------------------
    Combines Mood-Based (50%) + Content-Based (50%) scores.
    If no liked songs, falls back to 100% mood-based.
    """
    mood_recs = mood_recommend(mood, genre, energy_level, n=30)

    if liked_ids and len(liked_ids) > 0:
        content_recs = content_based_recommend(liked_ids, n=30)

        if len(content_recs) > 0:
            hybrid_scores = {}

            # Mood scores (50%)
            max_m = mood_recs['score'].max() or 1
            for _, row in mood_recs.iterrows():
                hybrid_scores[row['id']] = 0.5 * (row['score'] / max_m)

            # Content scores (50%)
            max_c = content_recs['score'].max() or 1
            for _, row in content_recs.iterrows():
                sid = row['id']
                hybrid_scores[sid] = hybrid_scores.get(sid, 0) + 0.5 * (row['score'] / max_c)

            songs = read_songs()
            sorted_ids = sorted(hybrid_scores.items(), key=lambda x: x[1], reverse=True)[:n]
            top_ids = [s[0] for s in sorted_ids]

            result = songs[songs['id'].isin(top_ids)].copy()
            result['score'] = result['id'].map(dict(sorted_ids))
            result['match_percent'] = (result['score'] * 100).round(1)
            return result.sort_values('score', ascending=False)

    return mood_recs.head(n)


def get_similar_songs(song_id, n=6):
    """Find songs similar to a given song"""
    songs = read_songs()
    if song_id not in songs['id'].values:
        return pd.DataFrame()

    songs['text_features'] = songs['genre'] + ' ' + songs['mood'] + ' ' + songs['artist']
    tfidf = TfidfVectorizer()
    tfidf_matrix = tfidf.fit_transform(songs['text_features'])

    audio = songs[['tempo', 'energy', 'danceability', 'valence']].values
    scaler = MinMaxScaler()
    audio_scaled = scaler.fit_transform(audio)

    text_sim = cosine_similarity(tfidf_matrix)
    audio_sim = cosine_similarity(audio_scaled)
    combined = 0.4 * text_sim + 0.6 * audio_sim

    song_idx = songs[songs['id'] == song_id].index[0]
    sim_scores = sorted(enumerate(combined[song_idx]), key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:n + 1]

    result = songs.iloc[[i[0] for i in sim_scores]].copy()
    result['score'] = [i[1] for i in sim_scores]
    result['match_percent'] = (result['score'] * 100).round(1)
    return result

# FLASK ROUTES

@app.route('/')
def index():
    """Single page application"""
    songs = read_songs()
    genres = sorted(songs['genre'].unique().tolist())
    moods = ['Happy', 'Sad', 'Energetic', 'Calm', 'Romantic', 'Melancholic']
    return render_template('index.html', genres=genres, moods=moods,
                           total_songs=len(songs))


@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """API endpoint for getting recommendations"""
    data = request.get_json()
    mood = data.get('mood', 'Happy')
    genre = data.get('genre', 'All')
    energy = data.get('energy', None)
    liked_ids = data.get('liked_ids', [])
    algo = data.get('algorithm', 'hybrid')

    if energy is not None:
        energy = float(energy)

    if algo == 'mood':
        recs = mood_recommend(mood, genre, energy, n=12)
    elif algo == 'content' and liked_ids:
        recs = content_based_recommend(liked_ids, n=12)
    else:
        recs = hybrid_recommend(mood, genre, energy, liked_ids, n=12)

    result = recs.drop(columns=['text_features'], errors='ignore')
    return jsonify(result.to_dict('records'))


@app.route('/api/similar/<int:song_id>')
def api_similar(song_id):
    """API endpoint for similar songs"""
    similar = get_similar_songs(song_id, n=6)
    result = similar.drop(columns=['text_features'], errors='ignore')
    return jsonify(result.to_dict('records'))


@app.route('/api/songs')
def api_songs():
    """API endpoint to get all songs"""
    songs = read_songs()
    genre = request.args.get('genre', '')
    search = request.args.get('search', '')

    if genre and genre != 'All':
        songs = songs[songs['genre'] == genre]
    if search:
        q = search.lower()
        songs = songs[
            songs['title'].str.lower().str.contains(q) |
            songs['artist'].str.lower().str.contains(q)
        ]

    return jsonify(songs.to_dict('records'))

# RUN SERVER

if __name__ == '__main__':
    print("=" * 55)
    print("  AI-Based Music Recommendation System")
    print("  MCA Project - Single Page App")
    print("=" * 55)
    print(f"  Songs loaded: {len(read_songs())}")
    print("  No login required!")
    print("=" * 55)
    print("  Open http://127.0.0.1:5000 in your browser")
    print("=" * 55)
    app.run(debug=True, port=5000)


# http://127.0.0.1:5000