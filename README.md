# AI-Based Music Recommendation System

An AI-powered music recommendation system built using **Python, Flask, and Machine Learning algorithms**. The system recommends songs based on user mood, preferred genre, energy level, and liked songs.

The project implements multiple recommendation approaches including:

- Mood-Based Recommendation
- Content-Based Filtering
- Hybrid Recommendation System

---

## Features

### AI Music Recommendations

- Select mood:
  - Happy
  - Sad
  - Energetic
  - Calm
  - Romantic
  - Melancholic

- Choose preferred genre

- Adjust energy level

- Get personalized song recommendations

---

## Machine Learning Algorithms Used

### 1. Mood-Based Filtering

Maps user mood with audio features:

- Tempo
- Energy
- Danceability
- Valence

Uses:

```
Euclidean Distance
```

to find songs closest to the selected mood profile.

---

### 2. Content-Based Filtering

Finds similar songs using:

**Text Features**

- Artist
- Genre
- Mood

Algorithm:

```
TF-IDF Vectorization
```

**Audio Features**

Algorithm:

```
Cosine Similarity
```

---

### 3. Hybrid Recommendation System

Combines:

```
50% Mood-Based Recommendation
+
50% Content-Based Recommendation
```

to provide better recommendations.

---

## Technologies Used

### Backend

- Python
- Flask

### Machine Learning

- Scikit-learn
- NumPy
- Pandas

### Frontend

- HTML5
- CSS3
- JavaScript

### Data Storage

- CSV Dataset

---

## Installation & Setup

Clone repository:

```bash
git clone <repository-url>
```

Navigate to project folder:

```bash
cd AI-Music-Recommendation-System
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run application:

```bash
python app.py
```

Open browser:

```
http://127.0.0.1:5000
```

---

## Screenshots

### Home Page
<img width="1920" height="946" alt="image" src="https://github.com/user-attachments/assets/e6c59631-55a8-4212-b1ec-6c73b7463f36" />
<img width="1920" height="941" alt="image" src="https://github.com/user-attachments/assets/7813bbaf-96dd-4913-8994-e0b8488e4bbc" />

### Recommendations generated
<img width="1920" height="948" alt="image" src="https://github.com/user-attachments/assets/9d865116-16aa-4a84-94d9-f82319a17f4d" />

### Song details modal
<img width="1920" height="944" alt="image" src="https://github.com/user-attachments/assets/d0d95bb0-39e0-4b0c-b19e-3002ebc1670e" />

---

## Future Improvements

- User authentication
- Real Spotify API integration
- Larger music dataset
- Deep Learning recommendation model
- User listening history tracking

---
