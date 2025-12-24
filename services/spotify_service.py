import spotipy
from spotipy.oauth2 import SpotifyOAuth
import time


def get_spotify_client(token_info):
    """
    Create an authenticated Spotify client using token information.

    Args:
        token_info: Dictionary containing access token and related info

    Returns:
        spotipy.Spotify: Authenticated Spotify client
    """
    return spotipy.Spotify(auth=token_info['access_token'])


def refresh_token_if_needed(token_info, sp_oauth):
    """
    Check if token is expired and refresh if necessary.

    Args:
        token_info: Dictionary containing token information
        sp_oauth: SpotifyOAuth instance

    Returns:
        dict: Updated token info (refreshed if needed)
    """
    now = int(time.time())
    is_expired = token_info['expires_at'] - now < 60  # Refresh if less than 60 seconds left

    if is_expired and token_info.get('refresh_token'):
        token_info = sp_oauth.refresh_access_token(token_info['refresh_token'])

    return token_info


def get_playlist_info(playlist_id, spotify_client):
    """
    Fetch playlist information (name, description, etc.)

    Args:
        playlist_id: Spotify playlist ID
        spotify_client: Authenticated Spotify client

    Returns:
        dict: Playlist information
    """
    return spotify_client.playlist(playlist_id, fields='name,description,owner.display_name,tracks.total')


def get_playlist_tracks(playlist_id, spotify_client):
    """
    Fetch all tracks from a Spotify playlist with pagination.

    Args:
        playlist_id: Spotify playlist ID
        spotify_client: Authenticated Spotify client

    Returns:
        list: List of track dictionaries with name, artists, and album
    """
    tracks = []
    results = spotify_client.playlist_tracks(playlist_id)

    # Get first batch
    tracks.extend(results['items'])

    # Handle pagination - Spotify returns max 100 tracks at a time
    while results['next']:
        results = spotify_client.next(results)
        tracks.extend(results['items'])

    # Extract relevant track information
    extracted_tracks = []
    for item in tracks:
        track = item.get('track')
        if track and track.get('name'):  # Some tracks might be None (removed/unavailable)
            extracted_tracks.append({
                'name': track['name'],
                'artists': [artist['name'] for artist in track.get('artists', [])],
                'album': track.get('album', {}).get('name', ''),
                'duration_ms': track.get('duration_ms', 0)
            })

    return extracted_tracks
