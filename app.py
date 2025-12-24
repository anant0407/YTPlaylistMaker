from flask import Flask, render_template, session, request, jsonify
from flask_session import Session
import redis
from config import Config
from utils.decorators import both_auth_required
from utils.helpers import extract_playlist_id
from auth.spotify import spotify_login, spotify_callback, spotify_logout
from auth.youtube import youtube_login, youtube_callback, youtube_logout
from services.transfer_service import process_transfer

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Setup Redis for session storage
try:
    redis_client = redis.from_url(Config.SESSION_REDIS)
    app.config['SESSION_REDIS'] = redis_client
except Exception as e:
    print(f"Warning: Could not connect to Redis: {e}")
    print("Falling back to filesystem sessions")
    app.config['SESSION_TYPE'] = 'filesystem'

# Initialize session
Session(app)


# ========== Main Routes ==========

@app.route('/')
def index():
    """Main landing page"""
    spotify_connected = 'spotify_token' in session
    youtube_connected = 'youtube_token' in session

    # Get any success/error messages from query params
    success_msg = request.args.get('success')
    error_msg = request.args.get('error')

    return render_template(
        'index.html',
        spotify_connected=spotify_connected,
        youtube_connected=youtube_connected,
        success=success_msg,
        error=error_msg
    )


# ========== Spotify Auth Routes ==========

@app.route('/login/spotify')
def login_spotify():
    """Initiate Spotify OAuth flow"""
    return spotify_login()


@app.route('/callback/spotify')
def callback_spotify():
    """Handle Spotify OAuth callback"""
    return spotify_callback()


@app.route('/logout/spotify')
def logout_spotify():
    """Logout from Spotify"""
    return spotify_logout()


# ========== YouTube Auth Routes ==========

@app.route('/login/youtube')
def login_youtube():
    """Initiate YouTube OAuth flow"""
    return youtube_login()


@app.route('/callback/youtube')
def callback_youtube():
    """Handle YouTube OAuth callback"""
    return youtube_callback()


@app.route('/logout/youtube')
def logout_youtube():
    """Logout from YouTube"""
    return youtube_logout()


# ========== API Routes ==========

@app.route('/api/auth-status')
def auth_status():
    """Check authentication status for both services"""
    return jsonify({
        'spotify': 'spotify_token' in session,
        'youtube': 'youtube_token' in session
    })


@app.route('/api/transfer', methods=['POST'])
@both_auth_required
def transfer():
    """
    Transfer a Spotify playlist to YouTube.
    Requires both Spotify and YouTube authentication.
    """
    try:
        data = request.get_json()

        if not data or 'playlist_url' not in data:
            return jsonify({'error': 'Missing playlist_url parameter'}), 400

        playlist_url = data['playlist_url']

        # Extract playlist ID from URL
        try:
            playlist_id = extract_playlist_id(playlist_url)
        except ValueError as e:
            return jsonify({'error': str(e)}), 400

        # Get tokens from session
        spotify_token = session.get('spotify_token')
        youtube_token = session.get('youtube_token')

        # Process the transfer
        results = process_transfer(playlist_id, spotify_token, youtube_token)

        # Return results
        if results['success']:
            return jsonify(results), 200
        else:
            return jsonify(results), 500

    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500


# ========== Error Handlers ==========

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('index.html', error='Page not found'), 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return render_template('index.html', error='Internal server error'), 500


# ========== Main ==========

if __name__ == '__main__':
    # Check if required config is set
    if not Config.SPOTIFY_CLIENT_ID or not Config.YOUTUBE_CLIENT_ID:
        print("\n" + "="*60)
        print("ERROR: Missing required configuration!")
        print("="*60)
        print("\nPlease set up your .env file with the following:")
        print("  - SPOTIFY_CLIENT_ID")
        print("  - SPOTIFY_CLIENT_SECRET")
        print("  - YOUTUBE_CLIENT_ID")
        print("  - YOUTUBE_CLIENT_SECRET")
        print("\nSee .env.example for a template.")
        print("="*60 + "\n")
    else:
        print("\n" + "="*60)
        print("Spotify to YouTube Playlist Transfer")
        print("="*60)
        print("\nServer starting at http://localhost:5000")
        print("\nMake sure Redis is running on localhost:6379")
        print("  (or update REDIS_URL in .env)")
        print("="*60 + "\n")

        app.run(debug=True, host='0.0.0.0', port=5000)
