# Transcript Search

Search across multiple video transcripts using plain English. Powered by Google Gemini — finds the exact timestamp in the video where your topic is discussed.

---

## What it does

1. You type a plain-text query e.g. *"where did they discuss the bootstrap token"*
2. Gemini extracts the best keywords to search for
3. Application scans all transcript files locally for those keywords
4. Matching snippets are sent to Gemini which returns the top 5 most relevant timestamps
5. Each result includes a direct link to jump to that exact moment in the video

---

## Get a free Gemini API key

1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Sign in with any Google account — no credit card needed
3. Click **Get API Key** → **Create API Key**
4. Copy the key to .env file under the root directory
    ```
    GEMINI_API_KEY=<key_goes_here>
    ```

---

## Setup

```bash
# Clone and enter the project
git clone <your-repo-url>
cd transcript-analyzer

# Create Virtual Environment for the project
python -m venv .venv

# Add your API key
cp .env.example .env
# Open .env and replace "your-key-here" with your Gemini API key

# Run the application
./scripts/startup.sh

```

---

## Add your videos and transcripts

**1. Register your videos in `data/videos.json`:**
```json
[
    {
        "transcript": "E2E walk through.vtt",
        "link": "https://teams.microsoft.com/..."
    },
    {
        "transcript": "Sprint Review.srt",
        "link": "https://teams.microsoft.com/..."
    }
]
```

**2. Add transcript files to `data/transcripts/`:**
```
data/transcripts/
    E2E walk through.vtt
    Sprint Review.srt
```

> The transcript filename must match the video title exactly (without the extension).
> Supported formats: `.vtt`, `.srt`, `.txt`

**How to export transcripts from Teams:**
- Open the meeting recording in Teams
- Click the `...` menu → **Open in Microsoft Stream**
- Click the transcript panel → **Download transcript** → choose `.vtt`

---

## Run

```bash
search
```

```
What are you looking for? → bootstrap token validation

📄  E2E walk through.vtt
   🟢  [00:19:53]  Discussion of bootstrap token being invalid, expired, or already in use
    🎬  Jump to video   → https://scottlogic-my.sharepoint.com/...#t=1193
```

---

## Project structure

```
transcript-search/
├── data/
│   ├── transcripts/        ← put your .vtt / .srt / .txt files here
│   └── videos.json         ← register your video titles and links here
├── src/
│   ├── main.py
│   ├── config.py
│   ├── exceptions.py
│   ├── models/
│   ├── services/
│   └── utils/
├── .env                    ← your GEMINI_API_KEY goes here (not committed)
└── pyproject.toml
```

