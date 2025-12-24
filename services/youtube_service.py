from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from utils.helpers import dict_to_credentials


def get_youtube_client(credentials_dict):
    """
    Create an authenticated YouTube API client using credentials.

    Args:
        credentials_dict: Dictionary containing OAuth credentials

    Returns:
        Resource: YouTube API client
    """
    credentials = dict_to_credentials(credentials_dict)
    return build('youtube', 'v3', credentials=credentials)


def search_video(query, youtube_client, max_results=5):
    """
    Search for videos on YouTube matching the query.

    Args:
        query: Search query string
        youtube_client: Authenticated YouTube API client
        max_results: Maximum number of results to return (default: 5)

    Returns:
        list: List of video search results
    """
    try:
        request = youtube_client.search().list(
            part='snippet',
            q=query,
            type='video',
            maxResults=max_results,
            videoCategoryId='10'  # Music category
        )
        response = request.execute()
        return response.get('items', [])

    except HttpError as e:
        print(f"YouTube API search error: {e}")
        return []


def create_playlist(title, description, youtube_client, privacy_status='private'):
    """
    Create a new YouTube playlist.

    Args:
        title: Playlist title
        description: Playlist description
        youtube_client: Authenticated YouTube API client
        privacy_status: 'public', 'private', or 'unlisted' (default: 'private')

    Returns:
        str: Created playlist ID

    Raises:
        HttpError: If playlist creation fails
    """
    try:
        request = youtube_client.playlists().insert(
            part='snippet,status',
            body={
                'snippet': {
                    'title': title,
                    'description': description
                },
                'status': {
                    'privacyStatus': privacy_status
                }
            }
        )
        response = request.execute()
        return response['id']

    except HttpError as e:
        print(f"YouTube API playlist creation error: {e}")
        raise


def add_video_to_playlist(playlist_id, video_id, youtube_client):
    """
    Add a video to a YouTube playlist.

    Args:
        playlist_id: YouTube playlist ID
        video_id: YouTube video ID
        youtube_client: Authenticated YouTube API client

    Returns:
        dict: Response from the API

    Raises:
        HttpError: If adding video fails
    """
    try:
        request = youtube_client.playlistItems().insert(
            part='snippet',
            body={
                'snippet': {
                    'playlistId': playlist_id,
                    'resourceId': {
                        'kind': 'youtube#video',
                        'videoId': video_id
                    }
                }
            }
        )
        return request.execute()

    except HttpError as e:
        print(f"YouTube API add video error: {e}")
        raise


def get_playlist_url(playlist_id):
    """
    Generate the YouTube URL for a playlist.

    Args:
        playlist_id: YouTube playlist ID

    Returns:
        str: Full YouTube playlist URL
    """
    return f"https://www.youtube.com/playlist?list={playlist_id}"
