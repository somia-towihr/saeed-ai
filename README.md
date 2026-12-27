# Saeed AI — Learning Studio

**A personal teacher that adapts to you.**

Saeed is transitioning from its earlier tourism prototype to an adaptive educational application. This release is a private, single-owner beta: a real backend, AI integration, lesson library, and narrated MP4 rendering. The responsive Progressive Web App (PWA) can be installed on Android, iPhone and desktop once served over HTTPS. Native store binaries are not included.

## What works in this release

- Request a topic or upload a text-based PDF (up to 5 MB / 20 pages; extracts at most 18,000 characters, not necessarily the whole chapter).
- Generate a short 3–5 scene lesson in English or Arabic, using age and learning level in the AI prompt.
- Read a transcript, listen with the device's speech synthesis, take a quiz, and request a different explanation of a scene.
- Save generated lessons in SQLite and delete them with their video.
- Render an actual H.264/AAC MP4 using FFmpeg and a local synthetic voice. The instructor is an original static illustration, not a realistic or lip-synced human. Arabic video narration requires an installed Arabic eSpeak NG voice; browser speech depends on the device.
- Sign in with a private owner access code. This is not multi-user account registration or a production child-facing service.

## Start here (local development)

**You need:** Python 3.11+; an AI provider key for live generation; FFmpeg, eSpeak NG and fonts for video. No API key is included. Never place it in JavaScript or GitHub. Install Python dependencies:

```sh
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell instead:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

For a reproducible video environment, use the included Dockerfile (Linux fonts and voice tools are installed). On Debian/Ubuntu without Docker:

```sh
sudo apt-get install ffmpeg espeak-ng fonts-dejavu-core fonts-noto-core
```

The video renderer uses Linux font paths. Use Docker or WSL on Windows/macOS for MP4 rendering.

### Configure your private beta

1. Obtain a Gemini API key from <https://aistudio.google.com/apikey> if available in your region. Use an unbilled/free-tier project if available. Do not enable paid billing for this beta. Read provider terms and data handling first; do not send sensitive or copyrighted material without permission.
2. Generate two different random secrets using `python -c "import secrets; print(secrets.token_urlsafe(32))"` twice. One is your private access code; the other signs sessions. Keep them private.
3. Set environment variables. The `.env.example` file is documentation; the app does not automatically load `.env`.

macOS/Linux/WSL:

```sh
export SAEED_OWNER_CODE='YOUR_RANDOM_ACCESS_CODE'
export SAEED_SESSION_SECRET='YOUR_OTHER_RANDOM_SECRET'
export GEMINI_API_KEY='YOUR_PRIVATE_KEY'
export GEMINI_MODEL='gemini-2.5-flash-lite'
uvicorn app:app --host 127.0.0.1 --port 8000
```

Windows PowerShell:

```powershell
$env:SAEED_OWNER_CODE='YOUR_RANDOM_ACCESS_CODE'
$env:SAEED_SESSION_SECRET='YOUR_OTHER_RANDOM_SECRET'
$env:GEMINI_API_KEY='YOUR_PRIVATE_KEY'
$env:GEMINI_MODEL='gemini-2.5-flash-lite'
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>, enter your access code and create a lesson. If the configured model is not available, set `GEMINI_MODEL` to a compatible model listed by your provider. Live provider calls require your own key and available quota.

### Docker alternative

Create a private `.env` from `.env.example`, replace the placeholders and set your API key. Do not commit it. Run:

```sh
docker build -t saeed-ai .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -v saeed-data:/app/data saeed-ai
```

## Deploy and install on phones

Deploy the Docker container to a host that supports HTTPS, persistent disk, environment secrets, and FFmpeg rendering (request timeouts must allow video rendering). Use `SAEED_SECURE_COOKIE=1` in production. Mount persistent storage at `/app/data`. Keep the beta private; do not expose a public service until authentication, rate limiting, moderation, data retention, accessibility and child safety have been reviewed. Free hosting is not guaranteed and some free services cannot run FFmpeg or retain files. Check hosting terms and cost before deploying. GitHub Pages cannot run this Python backend.

- **iPhone:** open the HTTPS app in Safari, use Share > Add to Home Screen.
- **Android:** open in Chrome, use Install app / Add to Home screen.
- **Web:** open the same URL in a browser.

AI and video rendering require internet access to the backend. Only the static app shell is cached offline. No Apple or Google store listing is included. For native store distribution, add a native wrapper/build pipeline and complete the store review process later.

## 100 AED/month budget policy

Default limits are **30 AI requests and 10 new MP4 renders per calendar month (UTC)** for the entire beta. Failed provider calls count against the quota; existing MP4s can be reused. Set `SAEED_MONTHLY_LIMIT` and `SAEED_VIDEO_LIMIT` to lower values as needed. A request limit is not a monetary cap. Keep paid billing disabled, use local rendering and avoid paid hosting or subscriptions unless their total is confirmed under your budget. Local compute, electricity, storage and bandwidth may still cost money. No paid avatar API is integrated.

## Update your existing repository safely

Use the existing repository: <https://github.com/somia-towihr/saeed-ai>. Create a new branch, e.g. `feature/learning-studio`, and copy the contents of this release into the repository root (including `web/`, `tests/`, and dotfiles). Keep the old tourism files in Git history; this backend serves `web/index.html`, not any legacy root `index.html`. If the old GitHub Pages site is still enabled, it may still show the old site until you change its deployment. Review the diff, test locally, then open a pull request. Do not commit `.env`, data, keys or uploaded material.

## Validation

```sh
pip install pytest
pytest -q tests
```

The included tests use a mocked AI response (no API charges), verify authentication, validation, quota, lesson storage and deletion, alternative explanation endpoint, and actual local video generation when supported. The sample video is made from a test fixture, not a live AI response. Live API, cloud deployment, iOS/Android device testing and native store release are still pending. JavaScript syntax checks passed, but browser smoke testing was blocked by the local browser environment; the interactive UI has not been verified end to end.

## Next milestones

1. Validate real lesson accuracy and Arabic narration with consenting adult beta users.
2. Add verified source references, longer document retrieval, and visual diagrams that represent the lesson concepts.
3. Add per-user authentication and durable learning progress; implement child safety and privacy controls before serving minors.
4. Test a realistic virtual human avatar with explicit budget approval and proper likeness rights.
5. Validate the adaptive re-teaching hypothesis against existing products and measure comprehension gains before making novelty or effectiveness claims.

AI output can contain errors. This is an educational tool, not a medical decision aid. Do not upload patient records, personal data, or material you lack permission to process. PDF excerpts are sent to the configured AI provider; the raw PDF is not saved by this application. Generated lessons and videos are saved on the server until deleted. The private beta uses a shared owner code and is not designed for public access.

**Founder:** Somia · [@somia-towihr](https://github.com/somia-towihr)
