# AURALIS Python Music Player

A lightweight Flask music player that consumes:

`https://music-downoader-api.froxtdevil.workers.dev/search?song=<query>`

## Features

- Search songs through the supplied API.
- Displays title, artists, album, artwork, duration, year and other returned metadata.
- 96 / 160 / 320 kbps quality selection (when supplied by the API).
- Persistent bottom playback controller with play/pause, previous/next, seek, volume and repeat.
- Same-origin audio proxy with HTTP Range support for seeking.
- Explicit offline save using browser IndexedDB; offline tracks stay on the same browser/device.
- Service worker caches the app shell. Audio is saved only when the user selects **Save offline**.

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Deploy to Render using GitHub

1. Create a GitHub repository, for example `auralis-python-player`.
2. Add `app.py`, `requirements.txt`, and this `README.md` to the repository.
3. Commit and push the files to GitHub.
4. Sign in at https://render.com and choose **New + → Web Service**.
5. Connect GitHub and select your repository.
6. Configure:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Instance:** choose a plan suitable for your expected traffic.
7. Click **Create Web Service** and wait for the deploy to finish.
8. Open the `onrender.com` URL shown by Render. Test search, playback and offline save over HTTPS.

Render provides the `PORT` environment variable automatically. The included Flask development server is for local testing; Render runs Gunicorn.

## Important storage and rights notes

- Render's local filesystem may be ephemeral. This app does not store music on Render.
- Offline audio is stored in the visitor's browser IndexedDB. It is device/browser-specific, can be cleared by the browser or user, and is subject to available storage/quota. Users should save tracks while online.
- The service worker caches the app shell, not the entire streaming catalogue.
- Offline saving fetches the selected audio file. It may fail if the upstream CDN blocks the request, the browser runs out of storage, or the API/CDN changes its response behavior.
- The API response includes third-party audio URLs and copyright metadata. Use the API and audio only where you have the necessary rights and permissions, and follow the API provider's terms. This project does not grant music licenses.
- The API is an external dependency; availability, metadata fields, quality options and CDN URLs may change.

## Notes

The proxy currently permits HTTPS audio URLs only from `aac.saavncdn.com`, matching the uploaded sample response. If the provider changes its audio host, update `ALLOWED_AUDIO_HOSTS` in `app.py` after verifying the new host.
