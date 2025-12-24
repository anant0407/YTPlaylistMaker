from services.spotify_service import get_spotify_client, get_playlist_info, get_playlist_tracks
from services.youtube_service import get_youtube_client, create_playlist, search_video, add_video_to_playlist, get_playlist_url
from services.matching_service import create_search_query, find_best_match, get_match_details
from googleapiclient.errors import HttpError
import time


def process_transfer(spotify_playlist_id, spotify_token, youtube_token):
    """
    Main transfer orchestration function.
    Fetches tracks from Spotify playlist and creates matching YouTube playlist.

    Args:
        spotify_playlist_id: Spotify playlist ID
        spotify_token: Spotify token info from session
        youtube_token: YouTube credentials dict from session

    Returns:
        dict: Transfer results with statistics and details
    """
    results = {
        'success': False,
        'total': 0,
        'matched': 0,
        'added': 0,
        'failed': 0,
        'failed_tracks': [],
        'youtube_playlist_id': None,
        'youtube_playlist_url': None,
        'error': None
    }

    try:
        # Initialize API clients
        spotify_client = get_spotify_client(spotify_token)
        youtube_client = get_youtube_client(youtube_token)

        # Fetch Spotify playlist information
        playlist_info = get_playlist_info(spotify_playlist_id, spotify_client)
        playlist_name = playlist_info['name']
        playlist_owner = playlist_info.get('owner', {}).get('display_name', 'Unknown')

        # Fetch all tracks
        tracks = get_playlist_tracks(spotify_playlist_id, spotify_client)
        results['total'] = len(tracks)

        if not tracks:
            results['error'] = 'No tracks found in playlist'
            return results

        # Create YouTube playlist
        yt_title = f"{playlist_name} (from Spotify)"
        yt_description = f"Transferred from Spotify playlist '{playlist_name}' by {playlist_owner}"

        try:
            yt_playlist_id = create_playlist(yt_title, yt_description, youtube_client, privacy_status='private')
            results['youtube_playlist_id'] = yt_playlist_id
            results['youtube_playlist_url'] = get_playlist_url(yt_playlist_id)
        except HttpError as e:
            results['error'] = f'Failed to create YouTube playlist: {str(e)}'
            return results

        # Process each track
        for i, track in enumerate(tracks):
            track_result = {
                'name': track['name'],
                'artists': track['artists'],
                'status': 'pending',
                'reason': None,
                'youtube_match': None
            }

            try:
                # Create search query
                query = create_search_query(track)

                # Search YouTube
                search_results = search_video(query, youtube_client, max_results=5)

                if not search_results:
                    track_result['status'] = 'failed'
                    track_result['reason'] = 'No YouTube results found'
                    results['failed'] += 1
                    results['failed_tracks'].append(track_result)
                    continue

                # Find best match
                best_match = find_best_match(track, search_results)

                if not best_match:
                    track_result['status'] = 'failed'
                    track_result['reason'] = 'No good match found (score too low)'
                    results['failed'] += 1
                    results['failed_tracks'].append(track_result)
                    continue

                results['matched'] += 1
                video_id = best_match['id']['videoId']
                track_result['youtube_match'] = get_match_details(track, best_match)

                # Add to YouTube playlist
                try:
                    add_video_to_playlist(yt_playlist_id, video_id, youtube_client)
                    track_result['status'] = 'success'
                    results['added'] += 1

                    # Small delay to avoid rate limiting
                    time.sleep(0.5)

                except HttpError as e:
                    error_content = str(e.content) if hasattr(e, 'content') else str(e)

                    # Check if it's a quota error
                    if 'quotaExceeded' in error_content:
                        track_result['status'] = 'failed'
                        track_result['reason'] = 'YouTube API quota exceeded'
                        results['error'] = 'YouTube API quota exceeded. Please try again tomorrow.'
                        results['failed'] += 1
                        results['failed_tracks'].append(track_result)
                        # Stop processing remaining tracks
                        break

                    track_result['status'] = 'failed'
                    track_result['reason'] = f'YouTube API error: {str(e)}'
                    results['failed'] += 1
                    results['failed_tracks'].append(track_result)

            except Exception as e:
                track_result['status'] = 'failed'
                track_result['reason'] = f'Unexpected error: {str(e)}'
                results['failed'] += 1
                results['failed_tracks'].append(track_result)

        # Mark as successful if we created the playlist
        results['success'] = results['youtube_playlist_id'] is not None

    except Exception as e:
        results['error'] = f'Transfer failed: {str(e)}'
        results['success'] = False

    return results
