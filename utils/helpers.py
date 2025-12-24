import re
import secrets
from google.oauth2.credentials import Credentials


def extract_playlist_id(playlist_url):
    """
    Extract the Spotify playlist ID from a URL or return the ID if already provided.

    Args:
        playlist_url: Spotify playlist URL or ID

    Returns:
        str: The playlist ID

    Raises:
        ValueError: If the URL/ID format is invalid
    """
    # If it's already just an ID (alphanumeric string)
    if re.match(r'^[a-zA-Z0-9]+$', playlist_url):
        return playlist_url

    # Try to extract from URL
    # Format: https://open.spotify.com/playlist/PLAYLIST_ID?si=...
    pattern = r'spotify\.com/playlist/([a-zA-Z0-9]+)'
    match = re.search(pattern, playlist_url)

    if match:
        return match.group(1)

    raise ValueError("Invalid Spotify playlist URL or ID")


def credentials_to_dict(credentials):
    """
    Convert Google OAuth credentials object to a dictionary for session storage.

    Args:
        credentials: Google OAuth2 Credentials object

    Returns:
        dict: Credentials as a dictionary
    """
    return {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }


def dict_to_credentials(credentials_dict):
    """
    Convert a dictionary back to Google OAuth credentials object.

    Args:
        credentials_dict: Credentials dictionary from session

    Returns:
        Credentials: Google OAuth2 Credentials object
    """
    return Credentials(
        token=credentials_dict['token'],
        refresh_token=credentials_dict.get('refresh_token'),
        token_uri=credentials_dict['token_uri'],
        client_id=credentials_dict['client_id'],
        client_secret=credentials_dict['client_secret'],
        scopes=credentials_dict['scopes']
    )


def generate_secret_key():
    """
    Generate a secure random secret key for Flask.

    Returns:
        str: A random hex string suitable for use as SECRET_KEY
    """
    return secrets.token_hex(32)
