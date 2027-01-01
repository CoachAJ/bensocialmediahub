# 🧬 Pharmacist Ben's Social Media Hub & Promotion Engine

An automated, serverless promotional engine and interactive command center built to drive traffic to **[pharmacistbensacademy.com](https://pharmacistbensacademy.com)** (podcast archives & monthly Academy subscriptions) by distributing short-form motion video, GIFs, and platform-tailored copy across **TikTok, Instagram Reels, and X (Twitter)** via Buffer's Free Tier.

---

## 🌟 Key Features

1. **Strategic Conversion Funnel**: Every post hook, headline, and platform copy is engineered to direct viewers to the full episode archives at `pharmacistbensacademy.com/podcasts` and convert visitors into Academy members.
2. **Master Hub Web Interface**: A local browser-based command center (`http://localhost:5000`) with manifest inventory counters, service indicators, interactive Skool quiz previews, and an operator-authenticated execution trigger. Queue counts show as unavailable until a supported read-only endpoint is configured.
3. **Dual-Track Content Ingestion**:
   - **Track 1: Existing Google Drive Shorts (<3 min)**: Slices 9:16 vertical video, burns top headline hooks and bottom CTA banners, and crafts platform copy.
   - **Track 2: Podcast RSS Feeds**: Ingests *Pharmacist Ben's Bytes*, *The Mineral Way*, and *The Art of Aging Well*, generating dynamic vertical audiograms/motion clips with animated audio waveforms.
   - **Article Desk**: Opens a separate private Google Drive inbox for Ben-authored source files. Uploading does not publish an article.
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
| `GDRIVE_ARTICLE_INBOX_FOLDER_ID` | Dedicated private Drive folder for original article submissions |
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
* Open **Article Desk**, which links to a private Drive folder when its folder ID is configured in Netlify. Google Drive—not the public page—controls who can access files.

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

# Read-only check that the private article inbox is an active Drive folder
py -3.12 main.py --mode validate-intake
```

The `pilot` mode is a separate, one-item text-only X check. It requires exact
public copy, one canonical `https://pharmacistben.com` link, an explicit
approval flag, and the exact name of the sole configured X channel. Use it
only from the manual GitHub Actions form after reviewing the text; it is
intentionally not available through the Netlify dashboard or scheduled runs. A `Queued` result
means Buffer accepted the request, not that X published it. See the controlled
pilot instructions in `OPERATIONAL_GUIDE.md`.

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
   - `GDRIVE_ARTICLE_INBOX_FOLDER_ID`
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

### Private Article Inbox Setup

Create a new folder in the Google Drive account you manage for Ben:

`My Drive / Pharmacist Ben Article Inbox`

Keep it separate from `GDRIVE_EXISTING_FOLDER_ID`, which is the existing-short
video inbox. Share the article folder with Ben's upload account as Editor and
the service-account email as Viewer. Do not enable public or "Anyone with the
link" access.

Set the folder ID as `GDRIVE_ARTICLE_INBOX_FOLDER_ID` in GitHub Actions Secrets
and as a Netlify server-side environment variable with the same name. The ID is
used to make the Article Desk link; Drive permissions still decide who can open
the folder. Keep `GDRIVE_SERVICE_ACCOUNT_JSON` only in GitHub Actions Secrets.
The Article Desk does not proxy or store uploaded files.

After the folder is shared and configured, run `validate-intake`. It reads only
the folder's metadata; it does not list, download, or publish any article.
The current page is an upload doorway, not an article publisher. The
PharmacistBen.com site now has an `/articles/` archive and excerpt-first
`/feed.xml` generator, but its public article catalog is empty and is not
connected to Drive yet. Uploading does not publish website pages or social
posts.
Scheduled posting remains paused unless the repository variable
`ENABLE_UNATTENDED_POSTING` is explicitly set to `true`. Manual workflow
dispatch defaults to `validate-only`; the `all`, `shorts`, and `podcasts` modes
can queue real posts. GitHub's run summary reports source counts, Buffer
acceptances, and issue count. Subscribe to GitHub Actions failure notifications
for alerts; a post-queue publication reconciler is still future work.
