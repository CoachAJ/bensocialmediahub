# 🧬 Pharmacist Ben's Social Media Hub & Promotion Engine

An automated, serverless promotional engine and interactive command center built to drive traffic to **[pharmacistbensacademy.com](https://pharmacistbensacademy.com)** (podcast archives & monthly Academy subscriptions) by distributing short-form motion video, GIFs, and platform-tailored copy across **TikTok, Instagram Reels, and X (Twitter)** via Buffer's Free Tier.

---

## 🌟 Key Features

1. **Strategic Conversion Funnel**: Every post hook, headline, and platform copy is engineered to direct viewers to the full episode archives at `pharmacistbensacademy.com/podcasts` and convert visitors into Academy members.
2. **Master Hub Web Interface**: A local browser-based command center (`http://localhost:5000`) with manifest inventory counters, service indicators, interactive Skool quiz previews, and an operator-authenticated execution trigger. Queue counts show as unavailable until a supported read-only endpoint is configured.
3. **Dual-Track Content Ingestion**:
   - **Track 1: Existing Google Drive Shorts (<3 min)**: Slices 9:16 vertical video, burns top headline hooks and bottom CTA banners, and crafts platform copy.
   - **Track 2: Podcast RSS Feeds**: Ingests *Pharmacist Ben's Bytes*, *The Mineral Way*, and *The Art of Aging Well*, generating dynamic vertical audiograms/motion clips with animated audio waveforms.
4. **Buffer Free Tier Queue Protection**: Monitors pending queue limits (max 10 posts per channel) and routes platform-specific copy (TikTok, Instagram, and character-safe X copy).
5. **Interactive Skool Quizzes**: AI generates educational biological challenge quizzes and exports embeddable HTML cards for the Skool community.
6. **Guarded Daily Runs**: GitHub Actions is scheduled for 12:00 UTC, but unattended runs stay paused until the repository variable `ENABLE_UNATTENDED_POSTING` is explicitly set to `true`.

---

## 📁 Repository Structure

```text
podcast-promo-engine/
├── .github/
│   └── workflows/
│       └── pipeline.yml         # Daily automated GitHub Actions workflow
├── dashboard/
│   ├── index.html               # Master Hub Web Dashboard UI
│   ├── styles.css               # Modern dark-mode aesthetic styling
│   └── app.js                   # Dynamic stats polling & live log streaming
├── src/
│   ├── __init__.py
│   ├── config.py                # Environment configuration & credential decoders
│   ├── drive_sync.py            # Google Drive download & public clip upload
│   ├── gemini_processor.py      # Gemini 2.5 Flash multimodal analysis & CTAs
│   ├── video_cutter.py          # FFmpeg 9:16 vertical cutter with text escaping
│   ├── audiogram_generator.py   # Waveform motion video & GIF generator
│   ├── rss_ingest.py            # Parser for the 3 podcast RSS feeds
│   ├── buffer_publisher.py      # Buffer queue management & platform dispatch
│   ├── skool_generator.py       # Interactive Skool community HTML quiz builder
│   └── sheets_reporter.py       # Google Sheets event logger
├── templates/
│   └── quiz_template.html       # Standalone interactive quiz embed template
├── data/
│   └── processed.json           # Manifest tracking processed file IDs & GUIDs
├── main.py                      # CLI & pipeline orchestrator
├── server.py                    # Master Hub local web server (http://localhost:5000)
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start (Local Master Hub)

### 1. Install Dependencies
```bash
py -3.12 -m pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```

| Variable | Description |
| :--- | :--- |
| `GEMINI_API_KEY` | Google AI Studio key ([aistudio.google.com](https://aistudio.google.com)) |
| `BUFFER_API_KEY` | Buffer API key used by the modern Buffer CLI |
| `BUFFER_ACCESS_TOKEN` | Legacy environment-name fallback for `BUFFER_API_KEY`; don't use an old REST token |
| `BUFFER_ORGANIZATION_ID` | Buffer organization selected by the CLI |
| `BUFFER_PROFILE_IDS` | Comma-separated channel IDs (TikTok, Instagram, X) |
| `GDRIVE_SERVICE_ACCOUNT_JSON` | Base64-encoded or raw JSON of Google Cloud Service Account |
| `GDRIVE_EXISTING_FOLDER_ID` | Drive folder ID with pre-cut short videos |
| `GOOGLE_SHEET_ID` | Google Sheet ID for audit logging |

### 3. Launch the Master Hub Web Interface
```bash
py -3.12 server.py
```
Open your browser to:
👉 **`http://localhost:5000`**

From the Master Hub, you can:
* See Buffer queue status without displaying a guessed zero when queue data is unavailable.
* Check **Drive shorts inventory** and **podcast episodes monitored**.
* Use **"Run Pipeline Now"** for an operator-authenticated dispatch. The dashboard asks for a Netlify `RUN_TRIGGER_TOKEN`; the `dry-run` mode is a safe no-op.

---

## 🤖 Running via CLI

You can also run the orchestrator directly from your terminal:

```bash
# Full execution (Shorts + Podcasts)
py -3.12 main.py --mode all

# Process only uploaded Google Drive shorts
py -3.12 main.py --mode shorts

# Process only the 3 Podcast RSS Feeds
py -3.12 main.py --mode podcasts

# Safe no-op: performs no ingestion, Buffer calls, or publishing
py -3.12 main.py --mode dry-run

# Read-only Buffer organization and queue check; no content processing or posts
py -3.12 main.py --mode validate-only
```

---

## ☁️ Deploying to GitHub Actions

1. Create a GitHub repository and push this codebase:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Pharmacist Ben Promotion Engine & Master Hub"
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. Navigate to **Settings > Secrets and variables > Actions** in your GitHub repository.
3. Add the secrets matching `.env.example`:
   - `GEMINI_API_KEY`
   - `BUFFER_API_KEY` (or the supported `BUFFER_ACCESS_TOKEN` alias)
   - `BUFFER_ORGANIZATION_ID`
   - `BUFFER_PROFILE_IDS`
   - `BUFFER_PROFILE_MAP_JSON`
   - `GDRIVE_SERVICE_ACCOUNT_JSON`
   - `GDRIVE_EXISTING_FOLDER_ID`
   - `GDRIVE_RAW_FOLDER_ID`
   - `GDRIVE_OUTPUT_FOLDER_ID`
   - `GOOGLE_SHEET_ID`
   - `RSS_BENS_BYTES`
   - `RSS_MINERAL_WAY`
   - `RSS_AGING_WELL`

For the optional Netlify dashboard trigger, keep `GH_PAT` and a separate
`RUN_TRIGGER_TOKEN` in Netlify server-side environment variables. The dashboard
requests the operator token for each manual run and does not store it. Without
that token, the public function refuses to dispatch.
4. The workflow will run automatically daily at 12:00 UTC (8:00 AM EST) and can also be triggered manually under the **Actions** tab anytime!
