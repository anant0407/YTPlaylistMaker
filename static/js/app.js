// Handle transfer form submission
document.addEventListener('DOMContentLoaded', function() {
    const transferForm = document.getElementById('transferForm');

    if (transferForm) {
        transferForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const playlistUrl = document.getElementById('playlistUrl').value;
            const transferBtn = document.getElementById('transferBtn');
            const progressSection = document.getElementById('progressSection');
            const resultsSection = document.getElementById('resultsSection');

            // Reset UI
            progressSection.style.display = 'block';
            resultsSection.style.display = 'none';
            transferBtn.disabled = true;

            updateProgress(0, 'Starting transfer...');

            try {
                // Make API request
                const response = await fetch('/api/transfer', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        playlist_url: playlistUrl
                    })
                });

                const data = await response.json();

                // Update progress to 100%
                updateProgress(100, 'Transfer complete!');

                // Show results
                setTimeout(() => {
                    displayResults(data);
                    progressSection.style.display = 'none';
                    resultsSection.style.display = 'block';
                    transferBtn.disabled = false;
                }, 500);

            } catch (error) {
                updateProgress(0, 'Error: ' + error.message);
                transferBtn.disabled = false;

                setTimeout(() => {
                    progressSection.style.display = 'none';
                    displayResults({
                        success: false,
                        error: error.message
                    });
                    resultsSection.style.display = 'block';
                }, 1000);
            }
        });
    }
});

function updateProgress(percent, text) {
    const progressBar = document.getElementById('progressBar');
    const statusText = document.getElementById('statusText');

    if (progressBar) {
        progressBar.style.width = percent + '%';
        progressBar.setAttribute('aria-valuenow', percent);
    }

    if (statusText) {
        statusText.textContent = text;
    }
}

function displayResults(data) {
    const resultsContent = document.getElementById('resultsContent');

    if (!resultsContent) return;

    let html = '';

    if (data.error) {
        html = `
            <div class="alert alert-danger">
                <i class="bi bi-exclamation-triangle-fill"></i>
                <strong>Error:</strong> ${data.error}
            </div>
        `;
    } else if (data.success) {
        html = `
            <div class="alert alert-success">
                <i class="bi bi-check-circle-fill"></i>
                <strong>Success!</strong> Playlist transferred to YouTube.
            </div>

            <div class="card mb-3">
                <div class="card-body">
                    <h6>Statistics</h6>
                    <ul class="list-unstyled">
                        <li><strong>Total tracks:</strong> ${data.total}</li>
                        <li><strong>Successfully added:</strong> ${data.added} <span class="text-success">(${Math.round(data.added / data.total * 100)}%)</span></li>
                        <li><strong>Failed to add:</strong> ${data.failed} <span class="text-danger">(${Math.round(data.failed / data.total * 100)}%)</span></li>
                    </ul>

                    <a href="${data.youtube_playlist_url}" target="_blank" class="btn btn-danger">
                        <i class="bi bi-youtube"></i>
                        Open YouTube Playlist
                    </a>
                </div>
            </div>
        `;

        // Show failed tracks if any
        if (data.failed_tracks && data.failed_tracks.length > 0) {
            html += `
                <div class="card">
                    <div class="card-header">
                        <strong>Failed Tracks (${data.failed_tracks.length})</strong>
                    </div>
                    <div class="card-body">
                        <div class="list-group">
            `;

            data.failed_tracks.forEach(track => {
                const artists = track.artists.join(', ');
                const reason = track.reason || 'Unknown error';

                html += `
                    <div class="list-group-item">
                        <div class="d-flex w-100 justify-content-between">
                            <h6 class="mb-1">${track.name}</h6>
                        </div>
                        <p class="mb-1"><small class="text-muted">${artists}</small></p>
                        <small class="text-danger"><i class="bi bi-x-circle"></i> ${reason}</small>
                    </div>
                `;
            });

            html += `
                        </div>
                    </div>
                </div>
            `;
        }
    }

    resultsContent.innerHTML = html;
}
