def create_search_query(track):
    """
    Create an optimized search query for YouTube from a Spotify track.

    Args:
        track: Dictionary with 'name', 'artists', and 'album'

    Returns:
        str: Formatted search query
    """
    # Use first two artists to avoid overly long queries
    artists = ' '.join(track['artists'][:2]) if track['artists'] else ''
    track_name = track['name']

    # Primary format: "Artist - Track Name"
    if artists:
        return f"{artists} {track_name}"
    else:
        return track_name


def score_match(track, video_snippet):
    """
    Score how well a YouTube video matches a Spotify track.

    Args:
        track: Spotify track dictionary with 'name', 'artists', 'album'
        video_snippet: YouTube video snippet from search results

    Returns:
        int: Match score (higher is better)
    """
    score = 0
    video_title = video_snippet['title'].lower()
    video_channel = video_snippet.get('channelTitle', '').lower()
    track_name = track['name'].lower()

    # Core matching: track name in title
    if track_name in video_title:
        score += 50
    else:
        # Partial match: check if significant words from track name are present
        track_words = set(track_name.split())
        title_words = set(video_title.split())
        common_words = track_words & title_words
        if len(common_words) >= len(track_words) * 0.6:  # 60% of words match
            score += 30

    # Artist matching
    for artist in track['artists']:
        artist_lower = artist.lower()
        if artist_lower in video_title or artist_lower in video_channel:
            score += 20

    # Bonus for official indicators
    official_indicators = ['official', 'audio', 'music video', 'official video']
    for indicator in official_indicators:
        if indicator in video_title:
            score += 15
            break

    # Bonus for verified/official channel (VEVO, official artist channels)
    if 'vevo' in video_channel or 'official' in video_channel:
        score += 10

    # Penalty for unwanted content
    unwanted_keywords = ['cover', 'karaoke', 'instrumental', 'tutorial', 'how to play']
    for keyword in unwanted_keywords:
        # Only penalize if the keyword is NOT in the original track name
        if keyword in video_title and keyword not in track_name:
            score -= 15

    # Penalty for lyrics videos (unless track name includes "lyrics")
    if 'lyrics' in video_title and 'lyrics' not in track_name:
        score -= 10

    # Penalty for remixes (unless track name includes "remix")
    if 'remix' in video_title and 'remix' not in track_name:
        score -= 5

    # Penalty for live versions (unless track name includes "live")
    if 'live' in video_title and 'live' not in track_name:
        score -= 5

    return score


def find_best_match(track, search_results, threshold=40):
    """
    Find the best matching YouTube video from search results.

    Args:
        track: Spotify track dictionary
        search_results: List of YouTube search result items
        threshold: Minimum score required for a match (default: 40)

    Returns:
        dict or None: Best matching video item, or None if no good match
    """
    if not search_results:
        return None

    best_match = None
    best_score = 0

    for video in search_results:
        snippet = video.get('snippet', {})
        score = score_match(track, snippet)

        if score > best_score:
            best_score = score
            best_match = video

    # Only return match if score exceeds threshold
    if best_score >= threshold:
        return best_match

    return None


def get_match_details(track, video):
    """
    Get human-readable details about a match for display purposes.

    Args:
        track: Spotify track dictionary
        video: YouTube video item

    Returns:
        dict: Match details including title, channel, and URL
    """
    if not video:
        return None

    snippet = video.get('snippet', {})
    video_id = video.get('id', {}).get('videoId', '')

    return {
        'video_id': video_id,
        'title': snippet.get('title', ''),
        'channel': snippet.get('channelTitle', ''),
        'url': f"https://www.youtube.com/watch?v={video_id}",
        'thumbnail': snippet.get('thumbnails', {}).get('default', {}).get('url', '')
    }
