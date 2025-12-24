from flask import session, redirect, request, url_for
from spotipy.oauth2 import SpotifyOAuth
from config import Config


def get_spotify_oauth():
    """
    Create and return a SpotifyOAuth instance with the app's configuration.

    Returns:
        SpotifyOAuth: Configured OAuth handler
    """
    return SpotifyOAuth(
        client_id=Config.SPOTIFY_CLIENT_ID,
        client_secret=Config.SPOTIFY_CLIENT_SECRET,
        redirect_uri=Config.SPOTIFY_REDIRECT_URI,
        scope=Config.SPOTIFY_SCOPE,
        cache_handler=None,  # We handle tokens manually in session
        show_dialog=True  # Always show auth dialog
    )


def spotify_login():
    """
    Initiate Spotify OAuth flow.
    Redirects user to Spotify's authorization page.
    """
    sp_oauth = get_spotify_oauth()
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)


def spotify_callback():
    """
    Handle Spotify OAuth callback.
    Exchanges authorization code for access token and stores in session.
    """
    sp_oauth = get_spotify_oauth()

    # Clear any existing session data
    session.pop('spotify_token', None)

    # Get authorization code from callback URL
    code = request.args.get('code')

    if not code:
        # User denied authorization or error occurred
        error = request.args.get('error')
        return redirect(url_for('index', error=f'spotify_auth_failed: {error}'))

    try:
        # Exchange code for access token
        token_info = sp_oauth.get_access_token(code, check_cache=False)

        # Store token in session
        session['spotify_token'] = token_info

        return redirect(url_for('index', success='spotify_connected'))

    except Exception as e:
        return redirect(url_for('index', error=f'spotify_token_error: {str(e)}'))


def spotify_logout():
    """
    Remove Spotify authentication from session.
    """
    session.pop('spotify_token', None)
    return redirect(url_for('index', success='spotify_disconnected'))
