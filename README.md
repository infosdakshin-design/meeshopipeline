# Meesho Auto-Reel Pipeline

Automatically generates and posts a Meesho affiliate Reel to Instagram daily.

## Pipeline Overview

```
1_generate_script.py   → Claude generates a 30-sec product promo script
2_generate_audio.py    → gTTS converts script to MP3 audio
3_generate_video.py    → SadTalker (Google Colab) animates face.jpg + audio → talking-head MP4
4_postprocess_video.py → moviepy adds 9:16 framing, subtitles, CTA bar, bg music
5_post_to_instagram.py → Instagram Graph API uploads and publishes the Reel
```

Runs daily at **9:00 AM IST** via GitHub Actions.

## Setup

### 1. Add GitHub Secrets
Go to repo → Settings → Secrets and variables → Actions → New repository secret:

| Secret | Value |
|--------|-------|
| `INSTAGRAM_ACCESS_TOKEN` | Long-lived token from Meta Developer portal |
| `INSTAGRAM_USER_ID` | `17841460900732055` |
| `ANTHROPIC_API_KEY` | Your Claude API key |
| `COLAB_TRIGGER_URL` | (optional) Webhook URL to trigger Colab notebook |

### 2. Add required files
- `face.jpg` — forward-facing portrait photo (South Indian woman, AI-generated)
- `assets/bg_music.mp3` — background music (royalty-free, ~60s loop)

### 3. Run manually first
Go to Actions → Daily Meesho Reel Pipeline → Run workflow

## Notes
- Step 3 (video generation) requires a GPU and runs in Google Colab
- Steps 1, 2, 4, 5 run on GitHub's free Ubuntu runners
- Final Reel is uploaded as a GitHub Release asset (public URL needed for Instagram API)
- Posts are tagged with #Meesho #MeeshoPicks etc. and prompt users to comment LINK for affiliate link
