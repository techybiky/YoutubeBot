**Repository Purpose**: This repo automates short YouTube videos from popular Reddit posts. It follows a simple pipeline: fetch Reddit posts -> rewrite into a short script -> generate speech -> render short video -> upload to YouTube.

**High-Level Architecture**
- **`main.py`**: Orchestrator. Pulls posts, skips seen ones, and runs the pipeline for each post (`process_one_post`).
- **`reddit_fetcher.py`**: Responsible for retrieving posts and tracking `seen` posts in `seen.db` (SQLite). Key symbols: `fetch_top_posts(limit)`, `is_seen(id)`, `mark_seen(id)`.
- **`rewriter.py`**: Converts Reddit title/body into a spoken-style script. Tries OpenAI (`OPENAI_API_KEY`) first (calls `gpt-4o-mini`), then falls back to a Hugging Face model via `HF_TOKEN` (model: `mistralai/Mistral-7B-Instruct-v0.3`). Key function: `rewrite_to_short(title, body, max_words=90)`.
- **`voice_gen.py`**: Produces TTS. Preferred provider is ElevenLabs (`ELEVENLABS_API_KEY`); fallback to `gTTS` if ElevenLabs unavailable. Key function: `text_to_speech(text, out_path)`.
- **`video_maker.py`**: Builds a vertical short (1080x1920) using MoviePy. Important behavior: caption splitting with `split_lines`, caption layout limits, fps=24, `make_short(audio_file, script, image_url, out_path)`.
- **`youtube_upload.py`**: Uploads video via Google API. Uses `client_secret.json` and stores credentials in `token.pkl`. Key functions: `get_youtube_service()` and `upload_short(...)`.

**Developer Setup & Quick Commands**
- Install dependencies (PowerShell):

```
pip install -r requirements.txt
```

- Create a `.env` file in the repo root with these variables as needed:

```
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
REDDIT_USER_AGENT=...
OPENAI_API_KEY=...      # optional, used if present
HF_TOKEN=...            # used if OPENAI_API_KEY missing/failed
ELEVENLABS_API_KEY=...  # optional, fallback uses gTTS
```

- Add Google OAuth client JSON at `client_secret.json` (same dir as `youtube_upload.py`). To perform initial OAuth, run this in Python REPL or a one-liner:

```
python -c "from youtube_upload import get_youtube_service; get_youtube_service()"
```

- Run the pipeline locally:

```
python main.py
```

**Important File/Runtime Conventions**
- Output directory: `videos/` (created by `main.py` / `video_maker.py`). Voice files and generated MP4s use the Reddit `id` as filename prefix.
- DB: `seen.db` (SQLite) lives in repo root; used to avoid reposting the same Reddit content.
- YouTube credentials: `token.pkl` is created automatically after OAuth; keep it private and do not commit.
- Fallbacks and keys: `rewriter.py` attempts OpenAI first, then HF. `voice_gen.py` attempts ElevenLabs first, then `gTTS`.

**Patterns & Project-Specific Notes for an AI Agent**
- Pipeline order matters: `fetch_top_posts` -> `rewrite_to_short` -> `text_to_speech` -> `make_short` -> `upload_short`. Keep transforms small and single-responsibility.
- Rewriter prompt: `rewrite_to_short` uses a concise prompt structure and a `max_words` parameter (default 90). When suggesting changes, preserve the prompt's hook/closer structure.
- Rate-limiting & politeness: `reddit_fetcher` pauses (`REQUEST_DELAY`) between subreddit calls and filters `over_18` and low-score posts (`MIN_SCORE=200`). Respect these settings in the agent's automated runs.
- Captioning: `video_maker` uses a naive `split_lines` with `wrap(..., max_chars)`. Caption count is limited (slices `lines[:8]`) and fonts are OS-dependent (uses `Arial-Bold`). When modifying rendering, check MoviePy font availability.
- Error handling: modules print and return `None` or raise; the orchestrator (`main.py`) catches exceptions per-post and continues. Keep changes conservative and robust to missing keys or temporary API failures.

**Integration & Secrets**
- External integrations: Reddit (PRAW), OpenAI (openai SDK), Hugging Face inference API (HTTP), ElevenLabs or gTTS (TTS), MoviePy for rendering, Google YouTube Data API for upload.
- Secrets are read from `.env` via `python-dotenv`. Do not hardcode tokens. Ensure `.env` and `client_secret.json` are excluded from source control.

**Common Tasks & Examples**
- Force a single-run test of the video creation pipeline using local files:

```
python -c "from rewriter import rewrite_to_short; from voice_gen import text_to_speech; from video_maker import make_short; s=rewrite_to_short('Sample title','Sample body'); t=text_to_speech(s,'test_voice.mp3'); make_short('test_voice.mp3', s, out_path='videos/test.mp4')"
```

- Re-run OAuth if `token.pkl` is invalid: remove `token.pkl` and re-run the `get_youtube_service()` one-liner above.

**What the agent should not assume**
- No CI/tests present. Don't add heavy test scaffolding without the maintainer's consent.
- Fonts and system codecs vary per OS — video rendering may fail on Windows if codecs/fonts are missing.

If anything in these notes is incorrect or you'd like the agent to expand any section (e.g., include a sample `.env.template` or add a Playbook for deployment), tell me which part to update.
