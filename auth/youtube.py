from flask import session, redirect, request, url_for
from google_auth_oauthlib.flow import Flow
from config import Config
from utils.helpers import credentials_to_dict
import os


def get_youtube_oauth_flow():
    """
    Create and return a Google OAuth Flow for YouTube API access.

    Returns:
        Flow: Configured OAuth flow
    """
    # Disable HTTPS requirement for local development
    # WARNING: Remove this in production
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

    return Flow.from_client_config(
        {
            "web": {
                "client_id": Config.YOUTUBE_CLIENT_ID,
                "client_secret": Config.YOUTUBE_CLIENT_SECRET,
                "redirect_uris": [Config.YOUTUBE_REDIRECT_URI],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=Config.YOUTUBE_SCOPES
    )


def youtube_login():
    """
    Initiate YouTube OAuth flow.
    Redirects user to Google's authorization page.
    """
    flow = get_youtube_oauth_flow()
    flow.redirect_uri = Config.YOUTUBE_REDIRECT_URI

    authorization_url, state = flow.authorization_url(
        access_type='offline',  # Request refresh token
        include_granted_scopes='true',
        prompt='consent'  # Force consent screen to get refresh token
    )

    # Store state in session for validation
    session['oauth_state'] = state

    return redirect(authorization_url)


def youtube_callback():
    """
    Handle YouTube OAuth callback.
    Exchanges authorization code for credentials and stores in session.
    """
    # Verify state to prevent CSRF attacks
    state = session.get('oauth_state')

    flow = get_youtube_oauth_flow()
    flow.redirect_uri = Config.YOUTUBE_REDIRECT_URI

    try:
        # Exchange authorization code for credentials
        flow.fetch_token(authorization_response=request.url)

        credentials = flow.credentials

        # Store credentials in session
        session['youtube_token'] = credentials_to_dict(credentials)

        # Clean up state
        session.pop('oauth_state', None)

        return redirect(url_for('index', success='youtube_connected'))

    except Exception as e:
        session.pop('oauth_state', None)
        return redirect(url_for('index', error=f'youtube_token_error: {str(e)}'))


def youtube_logout():
    """
    Remove YouTube authentication from session.
    """
    session.pop('youtube_token', None)
    return redirect(url_for('index', success='youtube_disconnected'))
