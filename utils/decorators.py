from functools import wraps
from flask import session, redirect, url_for, jsonify


def spotify_auth_required(f):
    """
    Decorator to require Spotify authentication for a route.
    Redirects to Spotify login if not authenticated.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'spotify_token' not in session:
            # For API endpoints, return JSON error
            if '/api/' in str(f):
                return jsonify({'error': 'Spotify authentication required'}), 401
            # For web routes, redirect to login
            return redirect(url_for('spotify_login'))
        return f(*args, **kwargs)
    return decorated_function


def youtube_auth_required(f):
    """
    Decorator to require YouTube authentication for a route.
    Redirects to YouTube login if not authenticated.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'youtube_token' not in session:
            # For API endpoints, return JSON error
            if '/api/' in str(f):
                return jsonify({'error': 'YouTube authentication required'}), 401
            # For web routes, redirect to login
            return redirect(url_for('youtube_login'))
        return f(*args, **kwargs)
    return decorated_function


def both_auth_required(f):
    """
    Decorator to require both Spotify and YouTube authentication.
    Convenience decorator that applies both auth checks.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'spotify_token' not in session:
            return jsonify({'error': 'Spotify authentication required'}), 401
        if 'youtube_token' not in session:
            return jsonify({'error': 'YouTube authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function
