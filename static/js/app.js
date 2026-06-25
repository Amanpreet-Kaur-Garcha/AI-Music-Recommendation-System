// AI Music Recommendation System - JavaScript
var selectedMood = 'Happy';
var likedSongIds = [];

// Select mood
function selectMood(btn) {
    document.querySelectorAll('.mood-btn').forEach(function(b) { b.classList.remove('active'); });
    btn.classList.add('active');
    selectedMood = btn.getAttribute('data-mood');
}

// Update energy label
function updateEnergy(val) {
    document.getElementById('energyValue').textContent = val + '%';
}

// Get AI Recommendations
function getRecommendations() {
    var genre = document.getElementById('genreSelect').value;
    var energy = document.getElementById('energySlider').value / 100;
    var algo = document.getElementById('algoSelect').value;

    var resultsSection = document.getElementById('resultsSection');
    var songGrid = document.getElementById('songGrid');
    var algoInfo = document.getElementById('algoInfo');
    var resultInfo = document.getElementById('resultInfo');

    resultsSection.style.display = 'block';
    songGrid.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> AI is analyzing...</div>';

    var algoTexts = {
        'hybrid': '<strong>Hybrid Algorithm:</strong> Combining Mood-Based (50%) + Content-Based (50%) for best results.',
        'mood': '<strong>Mood-Based Algorithm:</strong> Mapping mood "' + selectedMood + '" to audio features and finding closest songs using Euclidean Distance.',
        'content': '<strong>Content-Based Algorithm:</strong> Using TF-IDF + Cosine Similarity on your liked songs\' features.'
    };
    algoInfo.innerHTML = algoTexts[algo] || algoTexts['hybrid'];

    fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            mood: selectedMood,
            genre: genre,
            energy: energy,
            liked_ids: likedSongIds,
            algorithm: algo
        })
    })
    .then(function(res) { return res.json(); })
    .then(function(songs) {
        resultInfo.textContent = '(' + songs.length + ' songs found)';
        songGrid.innerHTML = '';
        if (songs.length === 0) {
            songGrid.innerHTML = '<p style="color:#888; text-align:center; padding:20px;">No songs found. Try different filters.</p>';
            return;
        }
        songs.forEach(function(song) {
            songGrid.innerHTML += createSongCard(song);
        });
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    })
    .catch(function(err) {
        songGrid.innerHTML = '<p style="color:#e74c3c; text-align:center;">Error getting recommendations. Make sure the server is running.</p>';
    });
}

// Create song card HTML
function createSongCard(song) {
    var isLiked = likedSongIds.indexOf(song.id) !== -1;
    var matchText = song.match_percent ? song.match_percent + '% match' : '';
    return '<div class="song-card">' +
        '<div class="song-disc"><i class="fas fa-compact-disc"></i></div>' +
        '<div class="song-info">' +
            '<h4>' + song.title + '</h4>' +
            '<p class="song-artist">' + song.artist + ' &bull; ' + song.year + '</p>' +
            '<div class="song-tags"><span class="tag-genre">' + song.genre + '</span><span class="tag-mood">' + song.mood + '</span></div>' +
        '</div>' +
        (matchText ? '<div class="song-match">' + matchText + '</div>' : '') +
        '<div class="song-actions">' +
            '<button class="btn-icon btn-like ' + (isLiked ? 'liked' : '') + '" onclick="event.stopPropagation(); toggleLike(' + song.id + ', this)" title="Like"><i class="fas fa-heart"></i></button>' +
            '<button class="btn-icon btn-detail" onclick="event.stopPropagation(); showDetail(' + song.id + ')" title="Details"><i class="fas fa-info"></i></button>' +
        '</div>' +
    '</div>';
}

// Toggle like
function toggleLike(songId, btn) {
    var idx = likedSongIds.indexOf(songId);
    if (idx === -1) {
        likedSongIds.push(songId);
        btn.classList.add('liked');
        notify('Song liked! Your recommendations will improve.', 'success');
    } else {
        likedSongIds.splice(idx, 1);
        btn.classList.remove('liked');
        notify('Song removed from likes.', 'info');
    }
}

// Show song detail modal
function showDetail(songId) {
    var overlay = document.getElementById('modalOverlay');
    var content = document.getElementById('modalContent');
    content.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Loading...</div>';
    overlay.classList.add('show');

    // Get song details from browse data or API
    fetch('/api/songs')
    .then(function(res) { return res.json(); })
    .then(function(songs) {
        var song = songs.find(function(s) { return s.id === songId; });
        if (!song) { content.innerHTML = '<p>Song not found</p>'; return; }

        var html = '<h2 class="modal-title">' + song.title + '</h2>' +
            '<p class="modal-artist">' + song.artist + '</p>' +
            '<p class="modal-meta">Album: ' + song.album + ' &bull; Year: ' + song.year + ' &bull; ' + song.duration + 's</p>' +
            '<div class="song-tags" style="margin-bottom:15px"><span class="tag-genre">' + song.genre + '</span><span class="tag-mood">' + song.mood + '</span></div>' +
            '<h3 style="font-size:15px; margin-bottom:10px;"><i class="fas fa-sliders-h" style="color:#4a69bd;"></i> Audio Features</h3>' +
            featureBar('Tempo', song.tempo, 'bar-tempo', Math.round(song.tempo * 200) + ' BPM') +
            featureBar('Energy', song.energy, 'bar-energy', Math.round(song.energy * 100) + '%') +
            featureBar('Danceability', song.danceability, 'bar-dance', Math.round(song.danceability * 100) + '%') +
            featureBar('Valence', song.valence, 'bar-valence', Math.round(song.valence * 100) + '%');

        content.innerHTML = html;

        // Load similar songs
        fetch('/api/similar/' + songId)
        .then(function(res) { return res.json(); })
        .then(function(similar) {
            if (similar.length > 0) {
                var simHtml = '<h3 class="similar-title"><i class="fas fa-random"></i> Similar Songs (AI)</h3><div class="similar-list">';
                similar.forEach(function(s) {
                    simHtml += '<div class="similar-item" onclick="closeModal(); showDetail(' + s.id + ')">' +
                        '<div><div class="s-title">' + s.title + '</div><div class="s-artist">' + s.artist + '</div></div>' +
                        '<div class="s-match">' + s.match_percent + '%</div></div>';
                });
                simHtml += '</div>';
                content.innerHTML += simHtml;
            }
        });
    });
}

function featureBar(label, value, cls, text) {
    var pct = Math.round(value * 100);
    return '<div class="feature-bar-item"><span>' + label + '</span><div class="bar-bg"><div class="bar-fill ' + cls + '" style="width:' + pct + '%">' + text + '</div></div></div>';
}

function closeModal() {
    document.getElementById('modalOverlay').classList.remove('show');
}

// Notification
function notify(msg, type) {
    var existing = document.querySelector('.notify');
    if (existing) existing.remove();
    var div = document.createElement('div');
    div.className = 'notify';
    div.innerHTML = msg;
    div.style.cssText = 'position:fixed;top:20px;right:20px;padding:12px 20px;border-radius:8px;font-size:14px;z-index:9999;' +
        (type === 'success' ? 'background:#d4edda;color:#155724;border:1px solid #c3e6cb;' : 'background:#d1ecf1;color:#0c5460;border:1px solid #bee5eb;');
    document.body.appendChild(div);
    setTimeout(function() { div.style.opacity = '0'; div.style.transition = 'opacity 0.3s'; setTimeout(function() { div.remove(); }, 300); }, 2000);
}

// Search/browse songs
function searchSongs() {
    var search = document.getElementById('searchInput').value;
    var genre = document.getElementById('browseGenre').value;
    fetch('/api/songs?search=' + encodeURIComponent(search) + '&genre=' + encodeURIComponent(genre))
    .then(function(res) { return res.json(); })
    .then(function(songs) {
        var grid = document.getElementById('browseGrid');
        grid.innerHTML = '';
        songs.forEach(function(song) { grid.innerHTML += createSongCard(song); });
    });
}

// Load all songs on page load
document.addEventListener('DOMContentLoaded', function() { searchSongs(); });
