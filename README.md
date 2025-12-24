# Spotify to YouTube Playlist Transfer

A Python Flask web application that transfers your Spotify playlists to YouTube. Connect both services, paste a Spotify playlist URL, and get a matching YouTube playlist automatically created!

## Features

- OAuth authentication for both Spotify and YouTube (secure, no passwords stored)
- Intelligent song matching algorithm
- Automatic YouTube playlist creation
- Progress tracking and detailed results
- Privacy-focused (playlists created as private by default)
- Clean, responsive web interface

## Prerequisites

Before you begin, you'll need:

1. **Python 3.8+** installed
2. **Redis** running locally (for session storage)
3. **Spotify Developer Account** and app credentials
4. **Google Cloud Account** and YouTube API credentials

## Setup Instructions

### 1. Clone and Install Dependencies

```bash
# Navigate to the project directory
cd playlistmaker

# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Set Up Spotify API

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Log in with your Spotify account
3. Click "Create an App"
4. Fill in the app name and description
5. Once created, note your **Client ID** and **Client Secret**
6. Click "Edit Settings"
7. Add `http://localhost:5000/callback/spotify` to **Redirect URIs**
8. Click "Save"

### 3. Set Up YouTube API

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (or select existing)
3. Enable the **YouTube Data API v3**:
   - Go to "APIs & Services" > "Library"
   - Search for "YouTube Data API v3"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Web application"
   - Add `http://localhost:5000/callback/youtube` to **Authorized redirect URIs**
   - Click "Create"
   - Note your **Client ID** and **Client Secret**

### 4. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and fill in your credentials:
   ```env
   # Generate a secret key with: python3 -c "import secrets; print(secrets.token_hex(32))"
   SECRET_KEY=your-generated-secret-key-here

   # Spotify credentials from Step 2
   SPOTIFY_CLIENT_ID=your-spotify-client-id
   SPOTIFY_CLIENT_SECRET=your-spotify-client-secret
   SPOTIFY_REDIRECT_URI=http://localhost:5000/callback/spotify

   # YouTube credentials from Step 3
   YOUTUBE_CLIENT_ID=your-youtube-client-id
   YOUTUBE_CLIENT_SECRET=your-youtube-client-secret
   YOUTUBE_REDIRECT_URI=http://localhost:5000/callback/youtube

   # Redis (default is fine for local development)
   REDIS_URL=redis://localhost:6379
   ```

### 5. Start Redis

Make sure Redis is running:

```bash
# macOS (with Homebrew):
brew services start redis

# Or run in foreground:
redis-server

# Linux:
sudo systemctl start redis

# Verify Redis is running:
redis-cli ping
# Should return: PONG
```

### 6. Run the Application

```bash
# Make sure virtual environment is activated
python app.py
```

The application will start at `http://localhost:5000`

## Usage

1. **Connect Accounts**:
   - Click "Connect Spotify" and authorize the app
   - Click "Connect YouTube" and authorize the app

2. **Transfer Playlist**:
   - Copy a Spotify playlist URL (e.g., `https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M`)
   - Paste it into the input field
   - Click "Transfer to YouTube"
   - Wait for the transfer to complete

3. **View Results**:
   - See statistics on successful and failed transfers
   - Get a link to your new YouTube playlist
   - Review any songs that couldn't be matched

## Important Notes

### YouTube API Quota Limits

The YouTube Data API has daily quota limits:

- **Free tier**: 10,000 units/day
- **Search**: 100 units per request
- **Create playlist**: 50 units
- **Add video to playlist**: 50 units per video

**Estimate**: You can transfer approximately 70 songs per day with the free tier.

For larger playlists, you may need to:
- Split transfers across multiple days
- Request a quota increase from Google
- Use a paid Google Cloud account

### Song Matching Accuracy

The app uses an intelligent matching algorithm that:
- Searches YouTube for "Artist - Song Name"
- Scores results based on title, artist, and indicators like "official" or "audio"
- Avoids covers, karaoke versions, and remixes (unless in original song name)

**Expected accuracy**: 70-90% for popular songs, lower for obscure tracks.

Songs may fail to match if:
- They're not available on YouTube
- The song name or artist differs significantly
- The match score is below the threshold

### Privacy

- Spotify playlists: Reads only, no modifications
- YouTube playlists: Created as **private** by default
- Authentication tokens: Stored in Redis session (server-side)
- No data is permanently stored or sent to third parties

## Project Structure

```
playlistmaker/
├── app.py                      # Main Flask application
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create from .env.example)
├── .gitignore
├── README.md
│
├── auth/                       # OAuth authentication
│   ├── spotify.py
│   └── youtube.py
│
├── services/                   # Business logic
│   ├── spotify_service.py      # Spotify API interactions
│   ├── youtube_service.py      # YouTube API interactions
│   ├── matching_service.py     # Song matching algorithm
│   └── transfer_service.py     # Transfer orchestration
│
├── static/                     # Frontend assets
│   ├── css/style.css
│   └── js/app.js
│
├── templates/                  # HTML templates
│   ├── base.html
│   └── index.html
│
└── utils/                      # Utilities
    ├── decorators.py           # Auth decorators
    └── helpers.py              # Helper functions
```

## Troubleshooting

### "Could not connect to Redis"

- Make sure Redis is running: `redis-cli ping`
- Check Redis URL in `.env` matches your Redis configuration

### "Spotify authentication required" or "YouTube authentication required"

- Your session may have expired
- Try disconnecting and reconnecting the service

### "YouTube API quota exceeded"

- You've hit the daily API limit
- Wait until the next day (resets at midnight Pacific Time)
- Or request a quota increase from Google Cloud Console

### Songs not matching correctly

- The matching algorithm is conservative to avoid incorrect matches
- Some songs may have different names/artists on YouTube
- Check the failed tracks list for specific reasons

### Port 5000 already in use

Change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

Then update redirect URIs in Spotify and YouTube app settings.

## Development

### Running in Debug Mode

The app runs in debug mode by default. This enables:
- Auto-reload on code changes
- Detailed error messages
- Interactive debugger

For production, set `FLASK_ENV=production` in `.env`.

### Testing

Manual testing checklist:
- [ ] Connect Spotify and YouTube accounts
- [ ] Transfer a small playlist (5-10 songs)
- [ ] Verify YouTube playlist is created
- [ ] Check that most songs are matched correctly
- [ ] Test with playlist containing special characters
- [ ] Test error handling (invalid URL, quota exceeded)

## License

MIT License - feel free to use and modify as needed.

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

## Acknowledgments

- [Spotipy](https://github.com/spotipy-dev/spotipy) - Spotify API wrapper
- [Google API Python Client](https://github.com/googleapis/google-api-python-client) - YouTube API wrapper
- [Flask](https://flask.palletsprojects.com/) - Web framework
