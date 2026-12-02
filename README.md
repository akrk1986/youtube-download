# youtube-download

A Python-based YouTube downloader and media processing tool that uses `yt-dlp` for downloading videos/audio and processes metadata with special focus on Greek music.

## Features

- Download YouTube videos and playlists as MP4 files with embedded URL metadata and thumbnail (cover art)
- **Download ERTFlix programs** (Greek public broadcaster) using token API URLs
- Extract audio as MP3, M4A, and/or FLAC with embedded metadata and thumbnails
- List a video's chapters and export a segments CSV for the losslesscut-csv split workflow
- Process audio tags to identify and set Greek artists
- Detect the song composer from a Greek video description (`Μουσική:` / `Μουσική/Στίχοι:`) and set the Composer tag
- Handle subtitle downloads in multiple languages (Greek, English, Hebrew)
- Sanitize filenames for multiple languages (English, French, Turkish, Greek, Hebrew)
- Automatic artist detection from a curated database of Greek musicians
- Store source YouTube URL in both video and audio file metadata
- Automatic format fallback when preferred video/audio formats are unavailable
- **Control notifications** via `NOTIFICATIONS` environment variable
- **Local web app** (NiceGUI) that wraps the downloader with one-click presets — see [Web App](#web-app)

## Web App

A local browser UI ([NiceGUI](https://nicegui.io/)) wraps `main-yt-dlp.py`: pick a preset, tweak the
form, and Launch — output streams into a log. It shells out to the driver as a subprocess (the driver
is never modified). It has its own version and changelog and full docs in
[`webapp/README.md`](webapp/README.md).

```bash
source ../.venv-av-linux/bin/activate   # nicegui ships in requirements.txt
./webapp-yt-dlp.py                       # then open http://localhost:8081
./webapp-yt-dlp.py --port 9000           # or WEBAPP_PORT=9000 (precedence: CLI > env > config.json > 8081)
```

```powershell
..\.venv-av-windows\Scripts\activate      # Windows
python webapp-yt-dlp.py                   # then open http://localhost:8081
python webapp-yt-dlp.py --port 9000       # or WEBAPP_PORT=9000 (precedence: CLI > env > config.json > 8081)
```

## Usage

> **Script invocation:** Entry-point scripts carry a `#!/usr/bin/env python3` shebang and are
> executable, so they are invoked directly as `./script.py …` (not `python3 script.py …`).
> Activate the shared venv first — the shebang only selects the interpreter, it does not load the
> venv's site-packages — and keep the `./` prefix, since `.` is not on `PATH`.

```
usage: main-yt-dlp.py [-h] [--audio-format AUDIO_FORMAT]
                      [--video-download-timeout VIDEO_DOWNLOAD_TIMEOUT]
                      [--subs] [--no-log-file] [--progress] [--verbose]
                      [--show-urls] [--rerun] [--title TITLE]
                      [--artist ARTIST] [--album ALBUM] [--date DATE]
                      [--list-chapters {json,manual}] [--version]
                      [--with-audio | --only-audio | --ertflix-program]
                      [video_url]

Download YouTube playlist/video, optionally with subtitles.

positional arguments:
  video_url             Playlist/video URL (optional - will prompt if not provided)

options:
  -h, --help            Show this help message and exit

  --audio-format AUDIO_FORMAT
                        Audio format for extraction: mp3, m4a, flac, or comma-separated
                        list (e.g., mp3,m4a). (default: m4a)

  --video-download-timeout VIDEO_DOWNLOAD_TIMEOUT
                        Timeout in seconds for video downloads. If specified, applies to all sites.
                        If not specified, uses defaults: 300s for YouTube/Facebook, 3600s for other sites

  --subs                Download subtitles in Greek, English, and Hebrew (converted to SRT)

  --no-log-file         Disable logging to file (logs only to console)
                        By default, logs are written to Logs/yt-dlp_YYYYMMDD_HHMMSS.log

  --progress            Show yt-dlp progress bar and log detailed output to Logs/yt-dlp-progress.log

  --verbose, -v         Enable verbose (DEBUG) logging for detailed troubleshooting

  --show-urls           Allow urllib3/requests to log URLs (WARNING: may expose the Slack webhook URL)

  --rerun               Reuse URL from previous run (stored in Data/last_url.txt)
                        Ignored if video_url is provided

  --title TITLE         Custom title for output filename (ignored for playlists)
                        Use --title ask or --title prompt to be prompted for the title

  --artist ARTIST       Custom artist tag for audio files (ignored for playlists)
                        Use --artist ask or --artist prompt to be prompted for the artist

  --album ALBUM         Custom album tag for audio files (ignored for playlists)
                        Use --album ask or --album prompt to be prompted for the album

  --date DATE           Custom date tag, YYYY-MM-DD, e.g. the broadcast date
                        (ignored for playlists)

  --list-chapters {json,manual}
                        List chapters, create the segments CSV, then download the full
                        video and stop. Aborts on playlists or videos with no chapters.
                        - json: use yt-dlp's native chapters
                        - manual: parse a numbered tracklist from the description
                          (falls back to json if none is found)

  --version             Show program's version number and exit

audio extraction mode (mutually exclusive):
  --with-audio          Download videos AND extract audio (format specified by --audio-format)

  --only-audio          Extract ONLY audio, delete video files after extraction
                        (audio format specified by --audio-format)

  --ertflix-program     ERTFlix program mode: download video only (resolves token URLs,
                        ignores audio flags). Use for full ERTFlix programs.
```

### Parameter Details

**Positional Arguments:**
- `video_url` - YouTube or supported video site URL. If not provided, the script will prompt interactively.

**Audio Options:**
- `--audio-format` - Specify one or more formats: `m4a` (default), `mp3`, `flac`, or comma-separated (e.g., `mp3,m4a,flac`)
- `--with-audio` - Downloads both video (MP4) and audio in specified format(s)
- `--only-audio` - Downloads only audio, videos are deleted after extraction

**Video Processing:**
- `--list-chapters {json,manual}` - Create the segments CSV, download the full video, then stop (for the manual losslesscut-csv split workflow). Aborts on playlists or videos with no chapters; mutually exclusive with `--with-audio`/`--only-audio`/`--subs`.
  - `json` - use yt-dlp's native chapters.
  - `manual` - parse a title-first numbered tracklist from the description (`NN. Title  START - END`). This recovers segments that YouTube's auto-chapters drop when start times overlap or are out of order, and uses the description's authored boundaries. Falls back to `json` (with a warning) if no tracklist is found.
  - CSV hygiene (both modes): song titles drop a leading `NN.` track number and trailing periods; identical names get a unique `name(01)` suffix and are marked `SKIP` in the comment column (so recurring interview breaks are skipped downstream); the year is filled only in the first row.
- `--subs` - Downloads subtitles in Greek (el), English (en), and Hebrew (he), converted to SRT format and named `<video name>.<lang>.srt` to pair with the video

**Performance & Timeout:**
- `--video-download-timeout` - Override default timeout for video downloads (in seconds)
  - When specified: applies to all sites (YouTube, Facebook, and others)
  - When not specified: uses automatic defaults based on site
    - YouTube/Facebook: 300 seconds (5 minutes)
    - Other sites (e.g., ertflix.gr): 3600 seconds (1 hour)
  - Useful for slow connections or large files

**Logging & Debugging:**
- `--no-log-file` - Logs only to console, doesn't create log files in Logs/ directory
- `--progress` - Shows yt-dlp's progress bar and writes verbose download logs to `Logs/yt-dlp-progress.log`
- `--verbose` / `-v` - Enables DEBUG level logging for troubleshooting
- By default, application logs are written to `Logs/yt-dlp_YYYYMMDD_HHMMSS.log` (keeps last 5 log files)

**Custom Metadata (Single Videos Only):**
- `--title TITLE` - Override the output filename with a custom title
  - Use `--title ask` or `--title prompt` to be prompted interactively
  - Ignored for playlists (each video uses its own title)
  - The title is sanitized for safe filenames
- `--artist ARTIST` - Set custom artist tag in audio files
  - Use `--artist ask` or `--artist prompt` to be prompted interactively
  - Sets the artist tag only (album artist is left unset)
  - Ignored for playlists
  - Takes precedence: the artist is not derived from the video's artist/uploader, and the
    post-download Greek-artist detection is skipped so the custom value is never overwritten
  - Without `--artist`, the artist tag is taken from the video's own artist field, falling back to
    the uploader; when the source credits neither, the tag is set to `N/A` so the file is easy to
    spot and fill in later
- `--album ALBUM` - Set custom album tag in audio files
  - Use `--album ask` or `--album prompt` to be prompted interactively
  - Ignored for playlists
- `--date YYYY-MM-DD` - Set the date tag in the video and audio files (e.g. a broadcast date)
  - Must be a valid `YYYY-MM-DD` date; the full date is kept (some players, e.g. VLC, show only the
    year)
  - Ignored for playlists
  - `main-ertflix-series.py` passes the episode's broadcast date automatically

**Other:**
- `--rerun` - Reuse URL from previous run without having to paste it again
  - Every run saves the validated URL to `Data/last_url.txt`
  - Use `--rerun` without providing a URL to reuse the last URL
  - Ignored if a URL is provided on the command line
  - Useful for repeated testing/downloading of the same URL
- `--version` - Displays the program version (matches CHANGELOG timestamp)
- `-h` / `--help` - Shows help message with all options

## Input URL Types

The tool supports different types of YouTube URLs, each with different behavior:

### Single Video Without Chapters
**URL format:** `https://youtube.com/watch?v=VIDEO_ID`

Downloads a single video file with embedded thumbnail (cover art). If `--with-audio` is specified, extracts audio with metadata (title, uploader, thumbnail).

**Example:**
```bash
./main-yt-dlp.py --with-audio "https://youtube.com/watch?v=dQw4w9WgXcQ"
```

### Single Video With Chapters
**URL format:** `https://youtube.com/watch?v=VIDEO_ID` (video must have chapters in description)

With `--list-chapters {json,manual}`, the tool:
- Detects the video's chapters (native yt-dlp chapters for `json`, or a numbered tracklist parsed from the description for `manual`)
- Displays the chapter list with timing information (start time, end time, duration)
- **Creates a CSV file** (`segments-hms-full.txt`) with chapter metadata for manual editing:
  - Columns: start time, end time, song name, original song name, artist name, album name, year, composer, comments
  - Includes comment lines with video title, artist/uploader, and URL
  - Pre-fills chapter titles and the year (from the video upload date, in the first row only)
  - Cleans song titles (drops a leading `NN.` track number and trailing periods); de-duplicates identical names (`name(01)`, …) and marks every repeat as `SKIP` in the comment column
- Downloads the full video, then stops. You split the segments later from the CSV with the sibling **losslesscut-csv** tool.

**Example:**
```bash
# Native chapters -> CSV + full video
./main-yt-dlp.py --list-chapters json "https://youtube.com/watch?v=VIDEO_ID"

# Numbered tracklist parsed from the description -> CSV + full video
./main-yt-dlp.py --list-chapters manual "https://youtube.com/watch?v=VIDEO_ID"
```

**CSV File Output:**
The generated `segments-hms-full.txt` file contains:
```csv
start time,end time,song name,original song name,artist name,album name,year,composer,comments
# Title: 'Video Title Here'
# Artist/Uploader: 'Channel Name'
# URL: https://youtube.com/watch?v=VIDEO_ID
000000,000300,Chapter 1 Title,,,,2023,,
000300,000700,Chapter 2 Title,,,,2023,,
```
This CSV can be manually edited to add missing metadata (original song names, artists, composers, etc.) before importing into other tools.

### Playlist
**URL format:** `https://youtube.com/playlist?list=PLAYLIST_ID`

Downloads all videos in the playlist. Each video is processed individually with its own metadata.

**Example:**
```bash
./main-yt-dlp.py --with-audio --subs "https://youtube.com/playlist?list=PLxxxxxxxx"
```

### Audio Format Selection

You can choose one or more output audio formats using comma-separated values:

- `--audio-format m4a` (default) - Extract as M4A with MP4/iTunes atoms (lossy)
- `--audio-format mp3` - Extract as MP3 with ID3v2 tags (lossy)
- `--audio-format flac` - Extract as FLAC with Vorbis Comments (lossless, larger files)
- `--audio-format mp3,m4a` - Extract both MP3 and M4A formats
- `--audio-format mp3,m4a,flac` - Extract all three formats

**Note on M4A compatibility:** All M4A files produced by this tool include `-movflags +faststart`, placing the metadata (`moov`) atom before the audio data (`mdat`). This ensures tags (artist, album, etc.) are readable by hardware players such as the HiBy M300 even when cover art is large.

**Examples:**
```bash
# Single format - FLAC (lossless)
./main-yt-dlp.py --only-audio --audio-format flac "https://youtube.com/watch?v=VIDEO_ID"

# Multiple formats - MP3 and M4A
./main-yt-dlp.py --with-audio --audio-format mp3,m4a "https://youtube.com/watch?v=VIDEO_ID"

# All formats
./main-yt-dlp.py --only-audio --audio-format mp3,m4a,flac "https://youtube.com/playlist?list=PLxxxxxxxx"
```

**Note:** FLAC is a lossless format that preserves audio quality but produces larger file sizes compared to MP3/M4A.

## Common Workflows

### Download video only
```bash
./main-yt-dlp.py "https://youtube.com/watch?v=VIDEO_ID"
```

### Download with audio extraction (MP3)
```bash
./main-yt-dlp.py --with-audio "https://youtube.com/playlist?list=PLxxxxxxxx"
```

### List chapters and create the segments CSV
```bash
./main-yt-dlp.py --list-chapters manual "https://youtube.com/watch?v=VIDEO_ID"
# Creates: yt-chapters/segments-hms-full.txt + downloads the full video, then stops
```

### Download with subtitles
```bash
./main-yt-dlp.py --with-audio --subs "https://youtube.com/watch?v=VIDEO_ID"
```

### Download playlist with multiple audio formats
```bash
./main-yt-dlp.py --only-audio --audio-format mp3,m4a "https://youtube.com/playlist?list=PLxxxxxxxx"
```

### Rerun with same URL (convenient for testing)
```bash
# First run - saves URL to Data/last_url.txt
./main-yt-dlp.py --only-audio "https://youtube.com/watch?v=VIDEO_ID"

# Subsequent runs - reuse the saved URL
./main-yt-dlp.py --rerun --only-audio

# Try different options with same URL
./main-yt-dlp.py --rerun --with-audio --audio-format m4a
./main-yt-dlp.py --rerun --list-chapters manual
```

### Download with custom timeout (useful for slow connections)
```bash
# Set 10-minute timeout for all sites
./main-yt-dlp.py --only-audio --video-download-timeout 600 "https://youtube.com/watch?v=VIDEO_ID"

# Set 30-minute timeout for slow sites
./main-yt-dlp.py --with-audio --video-download-timeout 1800 "https://www.ertflix.gr/video/VIDEO_ID"
```

### Download with custom metadata
```bash
# Set custom title, artist, and album
./main-yt-dlp.py --only-audio --title "My Song Title" --artist "Artist Name" --album "Album Name" "URL"

# Be prompted for custom metadata interactively
./main-yt-dlp.py --only-audio --title ask --artist ask --album ask "URL"

# Mix: specify some, prompt for others
./main-yt-dlp.py --only-audio --title "Known Title" --artist prompt "URL"

# Set the date tag (e.g. the original broadcast date)
./main-yt-dlp.py --title "My Show S01E01" --date 2023-12-09 "URL"
```

### Download age-restricted or private videos using browser cookies
```bash
# Use cookies from Chrome browser (Windows, Linux, WSL)
export YTDLP_USE_COOKIES=chrome
./main-yt-dlp.py --only-audio "https://youtube.com/watch?v=VIDEO_ID"

# Use cookies from Firefox browser
export YTDLP_USE_COOKIES=firefox
./main-yt-dlp.py --with-audio "https://youtube.com/watch?v=VIDEO_ID"

# On Windows (PowerShell):
$env:YTDLP_USE_COOKIES="chrome"
./main-yt-dlp.py --only-audio "https://youtube.com/watch?v=VIDEO_ID"
```

**Note:** Browser cookies allow downloading videos that require authentication or age verification. The tool will use your logged-in browser session to access the video. Supported browsers: Chrome and Firefox.

**Which cookies are used:**

| `YTDLP_USE_COOKIES` | Cookies |
|---|---|
| unset | Firefox for Facebook URLs on native Windows; none for other sites, and none on WSL/Linux/macOS |
| `firefox` / `chrome` | that browser, for every site |
| `none` | none, not even for Facebook |
| any other value | Firefox, with a warning |

Facebook shows some videos only to a logged-in session, so on native Windows Facebook URLs use Firefox cookies unless you say otherwise. Other sites stay anonymous by default: cookies slow every request (see below) and downloading with a logged-in YouTube account risks it being rate-limited or flagged. On WSL/Linux/macOS there is no default, because the Windows Firefox profile can't be read there and yt-dlp fails with `could not find firefox cookies database`.

**Important:** When using cookies, the tool automatically:
- Disables yt-dlp's cache (`--no-cache-dir`) to ensure fresh authentication for each operation
- Adds 1-second delay between requests (`--sleep-requests 1`) to avoid YouTube rate limiting
- This prevents 403 errors and makes downloads more reliable, especially for long videos
- Downloads will be slower but much more stable for authenticated content

**Automatic retry without cookies:** The metadata probes that ask whether a URL is a playlist (and that enumerate a playlist's entries) retry once *without* the browser cookies when the first, cookie-bearing attempt fails. YouTube rejects a session it considers stale with `The page needs to be reloaded.`, which a browser rotating the cookies out from under yt-dlp produces routinely; since cookies matter only for restricted videos, the cookie-less retry answers the question for everything else. The failed attempt is logged at DEBUG only.

**Authentication hint on failure:** When a download fails with an error that looks like an authentication problem (sign-in required, private/members-only video, age restriction, HTTP 403), the tool logs a warning suggesting the cause may be browser cookies — either that none are configured (set `YTDLP_USE_COOKIES=firefox` or `chrome`) or that the configured cookies are missing/expired/for the wrong browser.

**Facebook 'Cannot parse data':** yt-dlp's Facebook extractor fails with `Cannot parse data` on a page variant Facebook serves at random, so each Facebook probe and download gets 4 attempts, 2 seconds apart (cookies only on the first). A video shown only to logged-in users fails every attempt, because logged-out Facebook returns a generic page with no video data. The tool then logs a hint naming the cookies it used (or how to turn them on) and exits with code 1 and a one-line `Download failed:` error, without a traceback.

### Configure download retry behavior

By default, yt-dlp will retry failed downloads up to 100 times. This handles temporary network issues and YouTube throttling. You can customize this behavior:

```bash
# Set custom retry limit (Linux, WSL, macOS)
export YTDLP_RETRIES=50
./main-yt-dlp.py --only-audio "https://youtube.com/watch?v=VIDEO_ID"

# On Windows (PowerShell):
$env:YTDLP_RETRIES="50"
./main-yt-dlp.py --only-audio "https://youtube.com/watch?v=VIDEO_ID"

# Use default of 100 retries (no environment variable needed)
./main-yt-dlp.py --only-audio "https://youtube.com/watch?v=VIDEO_ID"
```

**Note:** The retry count must be a positive integer. If `YTDLP_RETRIES` is unset or empty, the default of 100 retries is used. This is particularly useful for:
- Large files that may experience intermittent connection drops
- YouTube throttling on certain videos
- Unreliable network connections

### Apply an ffmpeg audio filter during extraction (FFMPEG_OPTS)

When set, `FFMPEG_OPTS` is passed verbatim to ffmpeg as `-af <value>` during the `ExtractAudio` postprocessor step. Mirrors the convention used in the sister `losslesscut-csv` project. Common uses:

```bash
# Linux/WSL/macOS — double amplitude
FFMPEG_OPTS='volume=2.0' ./main-yt-dlp.py --only-audio --audio-format m4a "URL"

# EBU R128 loudness normalisation
FFMPEG_OPTS='loudnorm=I=-16:TP=-1.5:LRA=11' ./main-yt-dlp.py --only-audio "URL"

# Windows PowerShell
$env:FFMPEG_OPTS='volume=2.0'
./main-yt-dlp.py --only-audio "URL"
```

**Notes:**
- The value is the body of an ffmpeg `-af` filter chain; no parsing or validation is done.
- Applied to audio extraction only (mp3 / m4a / flac). Video downloads (`yt-videos/`) are untouched.
- Scoped to the `ExtractAudio` postprocessor — does not collide with the M4A faststart, thumbnail-embed, or metadata postprocessors.

### Enable download notifications (Slack and Gmail)

The tool can send notifications when downloads start, succeed, fail, or are cancelled. Supports both Slack and Gmail — configure one, both, or neither.

**Control notifications with NOTIFICATIONS environment variable:**
```bash
# No notifications (default - opt-in model)
# Leave NOTIFICATIONS unset or set to empty/N/NO
./main-yt-dlp.py --only-audio "URL"

# Slack notifications only
export NOTIFICATIONS=S
./main-yt-dlp.py --only-audio "URL"

# Gmail notifications only
export NOTIFICATIONS=G
./main-yt-dlp.py --only-audio "URL"

# Both Slack and Gmail notifications
export NOTIFICATIONS=ALL
./main-yt-dlp.py --only-audio "URL"
```

**Accepted values** (case-insensitive):
- **Empty / N / NO**: No notifications (default)
- **S**: Slack notifications only
- **G**: Gmail notifications only
- **ALL**: Both Slack and Gmail notifications

**Add environment identifier with NOTIF_MSG:**
```bash
# Add custom suffix to notification titles (e.g., "PROD", "TEST", "DEV")
export NOTIFICATIONS=ALL
export NOTIF_MSG="PROD"
./main-yt-dlp.py --only-audio "URL"

# Result:
#   Slack title: "🚀 Download STARTED - PROD"
#   Gmail subject: "🚀 yt-dlp Download STARTED - PROD"
```

The `NOTIF_MSG` suffix helps distinguish notifications from different environments (production, testing, development, etc.). Whitespace-only values are ignored.

#### Setup

Create a file `git_excluded.py` in the project root (this file is not tracked by git):

**For Slack notifications:**
```python
SLACK_WEBHOOK = 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL'
```

**For Gmail notifications:**
```python
GMAIL_PARAMS = {
    'sender_email': 'sender@gmail.com',
    'sender_app_password': 'xxxx xxxx xxxx xxxx',  # Gmail App Password (16 characters)
    'recipient_email': 'recipient@gmail.com',
}
```

**Important for Gmail:**
- You must use a Gmail **App Password**, not your regular Gmail password
- Steps to set up:
  1. Enable 2-Step Verification: https://myaccount.google.com/security
  2. Generate App Password: https://myaccount.google.com/apppasswords
  3. Select app: "Mail", device: "Other (custom name)"
  4. Copy the 16-character password exactly as shown

#### What gets notified

Notifications are sent for these events:
- **Start**: When download begins (includes URL and selected parameters)
- **Success**: When download completes (includes file counts and elapsed time)
- **Failure**: When download fails (includes error message)
- **Cancelled**: When you press Ctrl+C (includes partial file counts)

Each notification includes a session ID `[YYYY-MM-DD HH:mm hostname]` to correlate start/end messages.

#### Troubleshooting Gmail authentication

If you see "Authentication failed" errors:
```bash
# Run diagnostic tool to test your Gmail configuration
./Tests-Standalone/test_gmail_auth.py
```

This will verify your credentials and show specific error messages if something is wrong.

## ERTFlix Support

The tool supports downloading from **ERTFlix** (Greek public broadcaster ERT's streaming platform) using token API URLs.

### How It Works

ERTFlix uses token API URLs that contain the actual playback URL as a URL-encoded parameter. The script:
1. Detects ERTFlix token API URLs automatically
2. Extracts the `content_URL` parameter
3. URL-decodes it to get the actual CDN playback URL
4. Downloads from the CDN with proper timeout (1.5 hours)

No API calls needed - just simple URL parsing!

### Interactive Series Browser (`main-ertflix-series.py`)

The fastest way to download an ERTFlix episode — no DevTools, no manual console paste, no clipboard juggling. Pick a program from a menu (or pass a series URL), pick season + episode, and the token URL is captured and handed off to `main-yt-dlp.py` automatically.

**One-time setup:**
```bash
source ../.venv-av-linux/bin/activate   # Windows: ..\.venv-av-windows\Scripts\activate
pip install -r requirements.txt         # installs playwright, questionary, rich
python -m playwright install chromium
```

> After every Chromium upgrade (re-run of `python -m playwright install chromium`), the persistent `.ertflix-profile/` may become incompatible and Chromium will die on launch. Recovery steps in [`Docs/PLAYWRIGHT-CHROMIUM-UPDATE.md`](Docs/PLAYWRIGHT-CHROMIUM-UPDATE.md).

**Usage:**
```bash
# Choose the program from a menu, then season + episode, then download video
./main-ertflix-series.py

# Same, audio-only as MP3 (unknown flags forward to main-yt-dlp.py)
./main-ertflix-series.py --only-audio --audio-format mp3

# Skip the program menu: a known program name opens that program
./main-ertflix-series.py --program Parea --only-audio
# → hand-off includes: --title "Parea S03E02"   NOTIF_MSG="Parea S03E02"

# Any other ERTFlix series: pass its URL (and a name for the title)
./main-ertflix-series.py "https://www.ertflix.gr/#/details/ERT_PS054741_E0" \
    --program Parea --only-audio --audio-format mp3

# Print the would-be hand-off command without running it (waits for Enter before exiting)
./main-ertflix-series.py --dry-run --only-audio

# Save every JSON response the page receives to Logs/ertflix-api-<timestamp>.jsonl (diagnostic)
./main-ertflix-series.py --log-api --dry-run

# Force headless (default is headed so you can log in the first time)
./main-ertflix-series.py --headless --program Parea

# Dump the rendered DOM + selector probes and exit (diagnostic)
./main-ertflix-series.py --debug-dom --program Parea
```

**Key features:**
- **Program menu**: without a URL, the script first asks for the program — Parea, To Alati tis Gis (Το Αλάτι της Γης) or Nykhta Stasou. The program's name goes into the title (`To Alati tis Gis S11E01`). Programs are listed in `funcs_ertflix_automation/programs.py`; add one there with its URL and episode order.
- **Persistent login**: Chromium profile is stored in `.ertflix-profile/` (gitignored). Log in once inside the headed window; cookies survive across runs. The script detects a redirect to the login/landing page and pauses so you can sign in before retrying.
- **Language change window**: after the page loads the script pauses and notifies you that now is the time to switch the page language in the browser if you wish, before pressing Enter to continue scraping.
- **Official numbers and broadcast dates**: the script reads the season and episode data the ERTFlix page loads, so seasons and episodes carry ERTFlix's own numbers — including gaps (To Alati tis Gis season 11 has episodes 1–5 and 8) — and each episode's original broadcast date (Greek time). An episode missing from that data keeps a number from its position on the page, using the program's episode order.
- **Episode table**: `#`, `Date`, `Duration`, `Title`, `Description`. The table title says the list's order: `Newest first`, `Oldest first`, or `Episode dates unknown, order same as on the site`. The episodes are shown in the site's order (Parea newest first, To Alati tis Gis oldest first).
- **Menus**: move with the arrow keys or type an item's number (`12` highlights item 12), then press Enter. PgUp/PgDn move a screenful and Home/End jump to the first/last item; long lists scroll inside the terminal. `q`/`0` quits; in the episode menu `s` goes back to the season selector.
- **Selected episode**: after you pick, the script logs `Selected S11E01: <title>` before starting the download.
- **Date tag**: when the broadcast date is known, the hand-off passes `--date <YYYY-MM-DD>` to `main-yt-dlp.py`, so the file's date tag is the original broadcast date (a `--date` you pass yourself wins).
- **Window stays open**: after the download (or a dry-run) the script waits for Enter, so the output stays readable when the terminal window would otherwise close.
- **`--program` flag**: names the program for `--title "<program> S<NN>E<NN>"` (zero-padded season + episode); the same string is set as `NOTIF_MSG` so Slack/Gmail notifications identify the episode. Without a URL, a known name opens that program directly. `NOTIFICATIONS=ALL` is set automatically.
- **Pass-through**: unknown flags go straight to `main-yt-dlp.py` — use `--only-audio`, `--audio-format`, `--subs`, etc. exactly as you would on the main script.
- **Fallback prompt**: on consoles where `prompt_toolkit` can't drive the TTY (e.g. PyCharm's Run console), the script falls back to a plain numbered `input()` list — the numbers you type match what the Rich table shows.
- **Dry-run**: `--dry-run` prints the hand-off command using `shlex.join(...)` so you can copy-paste the command even when `--title` contains whitespace.

### Capturing Token URLs (manual fallback)

If you prefer the classic manual flow, use the browser console script to capture token API URLs from ERTFlix:

1. **Navigate to ERTFlix video page** (e.g., `https://www.ertflix.gr/#/details/ERT_PS054741_E0`)
2. **Open DevTools** (F12) — DevTools must **not change the width** of the main window. Use the ⋮ menu in DevTools > Dock side and choose **"Dock to bottom"** or **"Undock into separate window"**. Docking to the left or right side narrows the main window below ERTFlix's responsive breakpoint and replaces the episode page with a "use the mobile app" screen. Applies to both Chrome and Firefox.
3. **Go to Console tab and clear it** (Firefox: trash icon, Chrome: circle with diagonal line)
4. **Load the capture script:**
   ```bash
   cat JS-files/capture-working-play-click.js
   # Copy output and paste into browser console, press Enter
   ```
5. **Click a Play button** and wait 3 seconds
6. **Token URL is automatically:**
   - Copied to clipboard (ready to paste)
   - Saved to Downloads folder as `concise-summary-YYYY-MM-DD-HHMMSS.txt`
   - Displayed in console summary

**Note:** The script automatically stops capturing after the summary to prevent console clutter. To capture another video, call `window.__enableCapture()` first, then click another Play button.

### Downloading ERTFlix Content

**Set browser cookies (required for authentication):**
```bash
export YTDLP_USE_COOKIES=firefox  # or chrome
```

**Download video only (recommended for full programs):**
```bash
./main-yt-dlp.py --ertflix-program "https://api.ertflix.opentv.com/urlbuilder/v1/playout/content/token?content_id=..."
```

**Download audio only:**
```bash
./main-yt-dlp.py --only-audio "https://api.ertflix.opentv.com/urlbuilder/v1/playout/content/token?content_id=..."
```

**Batch download multiple episodes:**
```bash
export YTDLP_USE_COOKIES=firefox

# Save URLs to file
cat > episodes.txt <<'EOF'
https://api.ertflix.opentv.com/.../token?content_id=EP1...
https://api.ertflix.opentv.com/.../token?content_id=EP2...
https://api.ertflix.opentv.com/.../token?content_id=EP3...
EOF

# Download all
while IFS= read -r url; do
  ./main-yt-dlp.py --ertflix-program "$url"
done < episodes.txt
```

### Token URL Format

```
https://api.ertflix.opentv.com/urlbuilder/v1/playout/content/token?
  content_id=DRM_PS027282_DASH&
  type=account&
  content_URL=https%3A%2F%2Fert-ucdn.broadpeak-aas.com%2Fbpk-vod%2F...%2Findex.mpd
```

The script automatically extracts and decodes the `content_URL` parameter.

### Browser Scripts

- **Production script** in `JS-files/`:
  - `capture-working-play-click.js` - Captures token API URLs from Play buttons with concise summary

- **Obsolete scripts** in `JS-files-diag/`:
  - `obsolete-extract-ertflix-urls.js` - Outdated (site changed)
  - `obsolete-extract-parea-urls-v4.js` - Outdated (site changed)

- **Diagnostic scripts** in `JS-files-diag/` (for debugging)

#### Capture Script Features

The `capture-working-play-click.js` script provides:
- ✅ **Concise summary** after 3 seconds showing video title, duration, and deduplicated URLs
- ✅ **Auto-clipboard copy** of token API URL (ready to paste immediately)
- ✅ **Auto-file download** to Downloads folder as `concise-summary-YYYY-MM-DD-HHMMSS.txt`
- ✅ **URL tracking** with type labels (TOKEN_API, SHAKA_PLAYER, VIDEO_RELATED)
- ✅ **Duplicate prevention** - stops multiple summaries from multiple Play clicks
- ✅ **Auto-capture stop** after summary to prevent console clutter
- ✅ **Manual controls**: `window.__printUrlSummary()`, `window.__enableCapture()`, etc.
- ✅ **Debug output** with instance ID tracking
- ✅ **Multi-instance detection** warns if script run multiple times

**Quick usage:**
1. Open ERTFlix video page, press F12 — dock DevTools to the bottom or undock it (not to the side)
2. Clear console (Firefox: trash icon, Chrome: circle icon)
3. Paste script and press Enter
4. Click Play button, wait 3 seconds
5. Token URL in clipboard, summary file in Downloads folder

### Key Features

- ✅ Automatic token URL detection and resolution
- ✅ CDN-independent timeout (1.5 hours, not affected by CDN provider changes)
- ✅ Browser cookie support via `YTDLP_USE_COOKIES`
- ✅ `--ertflix-program` flag for video-only downloads
- ✅ Works with `--only-audio` for audio extraction
- ✅ No API calls needed (simple URL parameter extraction)

## Utility Scripts

The helper scripts that stay with the download pipeline are documented in **[README-Utils.md](README-Utils.md)**:

- **URL Extraction Utility** (`Tests/main-test-url-extraction.py`) — extract valid video URLs from text/ODF documents
- **Mail Link Fetcher** (`Utils/main-fetch-mail-urls.py`) — download the FB/YouTube links you mail to yourself (Gmail over IMAP, labels track what's done)
- **Loudness Boost Suggester** (`Utils/main-suggest-boost.py`) — measure a URL's loudness and suggest an `FFMPEG_OPTS` boost
- **Trello → Artists JSON** (`Utils/main-get-artists-from-trello.py`) — rebuild `Data/artists.json` from a Trello export

The standalone audio-conversion, volume-boost, Dolby-Vision, Greek-singles duplicate, copy-tags-to-video, and qBittorrent utilities were moved out of this repo into the sibling **`av-utils`** project (`../av-utils`) on 2026-06-05. See `av-utils/README-Utils.md`.

## Output Structure

- `yt-videos/` - Downloaded MP4 video files
- Downloaded audio files, one top-level directory per format:
  - `yt-audio/` - M4A files (the default format → primary audio directory)
  - `yt-audio-mp3/` - MP3 files
  - `yt-audio-flac/` - FLAC files
- `yt-chapters/` - segments CSV (`segments-hms-full.txt`) created by `--list-chapters`

### File Naming

A single video is named after its title, sanitized and capped at 59 characters (so that the name
plus its longest extension, `.flac`, stays within 64). The embedded title tag is cut to 64 characters
after the download, so a long Facebook description no longer fills the title field in media players.
The cut happens only after the Greek-artist search has read the full title, so an artist credited at
the end of a long title is still found, and the video and its audio get the same title. This applies
to every file in `yt-videos/` and the audio folders, not only the new download.

**Facebook's engagement prefix is removed first.** Facebook reports a music video's title as
`17K views · 376 reactions | <real title> | <page>`, which used to land as
`17K views 376 reactions Vasiliki Stefanou ….m4a` — and, since the name is capped at 64 characters,
cost about 25 characters of the real title. Other videos carry `15K reactions · 3.2K shares | …` or
just `31 reactions | …`. Any leading run of `<count> <counter>` pairs is now stripped before the name
is built — one or more of them, in any order — and the same rule is applied to the embedded title
tag, so media players do not show it either. Only the counters `views`, `reactions` and `shares`
(singular or plural) count; a count followed by any other word, as in `3 Likes and a Song`, is kept.
The trade-off: a genuine title that starts with one of those counters, like `3 Views of Mount Fuji`,
loses it (`of Mount Fuji`).

Two further rules keep one download from clobbering another:

- **Titles that identify no particular video are replaced.** Facebook reports the title `Video` for
  many of its URL forms, so naming files after it would send every Facebook download to the same
  name. Such titles (`Video`, `untitled`, `NA`, `reel`, `watch`, …) are replaced with
  `<uploader> <upload date>`, e.g. `World Greek Radio 2026-07-25.m4a`. A missing uploader falls back
  to the title; a missing upload date is simply left out.
- **A name already taken in the output folder is disambiguated** with the video id, e.g.
  `World Greek Radio 2026-07-25 2526896364442531.m4a` (a `-2`, `-3` suffix is used for sources that
  report no id). The check is case-insensitive and covers every extension. When the title already
  fills the 59-character limit, its end is shortened to make room, so the id is never cut off.

Without the second rule yt-dlp would not overwrite the existing file — it would *keep the old media*
and write the new video's tags and cover art onto it, leaving a file whose audio and artwork come
from two different videos. The check cannot tell the same video from a different one with the same
name, so the first re-download of a video is saved with the id appended; since the id is unique per
video, later re-downloads reuse that name and are skipped.

Playlists keep yt-dlp's own naming, from each entry's own title; the final file name is capped at 64
characters, extension included.

## Automatic Cleanup

When performing video downloads (with or without audio), the script automatically cleans up leftover files from previous cancelled operations:

- **What gets cleaned**: All `*.ytdl` and `*.part` files in the `yt-videos/` folder
- **When it runs**: Before starting any new download
- **Why it's needed**: When you cancel a download (Ctrl+C), yt-dlp may leave temporary files behind
- **Notification**: You'll see a message like `Cleaned up 2 leftover file(s) from previous cancelled downloads`

This happens automatically - no configuration needed. The cleanup ensures a clean slate for each download and prevents disk space waste from incomplete downloads.

**Note**: Only leftover temporary files are removed. Completed video files (`.mp4`, `.webm`, `.mkv`) are never deleted.

## Requirements

### Supported Platforms
- **Windows** - Fully supported
- **Linux** - Fully supported (tested on WSL2)

### Dependencies
- Python 3.10+
- `yt-dlp` executable
  - **Windows**: Expected at `~/Apps/yt-dlp/yt-dlp.exe`
  - **Linux**: Must be in `$PATH`
- `ffmpeg` executable
  - **Windows**: Expected at `~/Apps/yt-dlp/ffmpeg.exe`
  - **Linux**: Must be in `$PATH`
- Python packages: `mutagen`, `yt-dlp`, `arrow`, `emoji`, `odfpy` (see `requirements.txt`)

## Installation

### Activate Shared Virtual Environment

The shared virtual environment is located at the `PycharmProjects` root and contains the combined dependencies for both `LosslessCut-csv` and `youtube-download`.

**Linux/WSL**:
```bash
source ../.venv-av-linux/bin/activate
```

**Windows**:
```cmd
..\.venv-av-windows\Scripts\activate
```

> **Note**: The shared venv uses Python 3.15 on Windows and system Python on Linux/WSL. No `pip install` step is required — packages are pre-installed.

### Install Python Dependencies (first-time setup only)
```bash
pip install -r requirements.txt
```

### Install yt-dlp and ffmpeg

**Windows:**
```bash
# Ensure yt-dlp and ffmpeg are available in ~/Apps/yt-dlp/
# Download from:
# - yt-dlp: https://github.com/yt-dlp/yt-dlp/releases
# - ffmpeg: https://ffmpeg.org/download.html
```

**Linux:**
```bash
# Install via package manager or download binaries
# Ensure both executables are in your $PATH

# Ubuntu/Debian example:
sudo apt install yt-dlp ffmpeg

# Or install yt-dlp via pip:
pip install yt-dlp

# Verify installation:
which yt-dlp
which ffmpeg
```

### Enable the Git Pre-Commit Hook (optional, once per clone)

A tracked git hook lints staged Python/JS/TS changes with the canonical linters before each commit. It also runs eslint and jshint, but only when the commit includes a JS/TS file. Enable it once per clone:

```bash
./Utils/install-git-hooks.py              # enable  (sets core.hooksPath=git-hooks)
./Utils/install-git-hooks.py --uninstall  # disable (unsets core.hooksPath)
```

It blocks the commit if any linter fails, and skips commits that touch only documentation or only a `VERSION = ...` line. Bypass a single commit with `git commit --no-verify`.

## Linting

The project runs its linter stack via `run-linters.py` (project root):

```bash
source ../.venv-av-linux/bin/activate
./run-linters.py                       # run all tools + PASS/FAIL summary
./run-linters.py --tool ruff           # run a single tool
./run-linters.py --tool ruff mypy ty   # run several tools; rich PASS/FAIL summary at the end
./run-linters.py --list                # list available tools
```

`--tool` accepts one or more tool names. Each tool runs, its pass/fail is cached, and a
`rich` columnar summary of every invoked tool is printed at the end (the run-all path prints
it too). The exit code is `0` only if all tools passed, else `1`, so the script doubles as the
pre-commit hook backend.

This project also lints the JavaScript in `JS-files/` — `eslint` and `jshint` run alongside
the Python tools (skipped automatically when no `.js` files are present).

## Documentation

- **[Configuring mp3tag to Display yt-dlp Generated Audio Files](Docs/Configuring%20mp3tag%20to%20display%20yt-dlp%20generated%20audio%20files.md)** - Guide for viewing and editing metadata in mp3tag for MP3, M4A, and FLAC files
- **[Artists File from Trello Update Guide](Docs/Artists-file-from-trello-update-guide.md)** - How to update the Greek artists database from Trello
- **[URL Validation Summary](Docs/URL-VALIDATION-SUMMARY.md)** - URL extraction utility and domain validation implementation details
- **[Code Quality Recommendations](Docs/code-quality-recommendations.md)** - Development guidelines and best practices
- **[Utility Scripts (README-Utils.md)](README-Utils.md)** - Documentation for the standalone `Utils/` helper scripts
- **[CHANGELOG.md](CHANGELOG.md)** - Main-script change history (`main-yt-dlp.py`, `main-ertflix-series.py`)
- **[CHANGELOG-Utils.md](CHANGELOG-Utils.md)** - Utility-script change history
- **[CHANGELOG-Project.md](CHANGELOG-Project.md)** - Project-wide tooling/dependency change history

## Greek Music Features

The tool includes specialized functionality for Greek music:

- **Artist Detection**: Automatically detects Greek artist names in video titles
- **Artist Database**: Curated list of ~100 Greek musicians maintained in Trello and exported to `Data/artists.json`
- **Name Variants**: Handles different name orders and Greek text variations
- **Filename Sanitization**: Properly handles English, French, Turkish, Greek, and Hebrew characters in filenames
- **Metadata Tagging**: Sets the artist tag automatically for detected Greek artists (album artist is reserved for the duplicate-staging workflow and is left unset)
- **Composer Detection**: When extracting audio from a single video, parses the description for a music credit — `Μουσική:`, `Μουσική/Στίχοι:`, or `Στίχοι/Μουσική:` (music, or music & lyrics by the same person) — and sets the Composer tag in MP3, M4A, and FLAC. Label matching is case- and diacritics-insensitive and tolerates whitespace around the words, slash, and colon; the labels live in extendable lists (`MUSIC_LABELS` / `LYRICS_LABELS`) so synonyms can be added. The captured name keeps its spacing and diacritics and runs to the end of that line. The first non-empty music credit wins. Skipped for playlists.

## Project Structure

- `main-yt-dlp.py` - Main entry point
- `funcs_*/` - Modular function packages organized by purpose
  - `funcs_for_main_yt_dlp/` - Main script helpers
  - `funcs_video_info/` - Video metadata and chapters
  - `funcs_utils/` - General utilities
  - `funcs_audio_processing/` - Audio tag processing (uses tag handlers from `common_av.tag_handlers`)
  - `funcs_ertflix_automation/` - ERTFlix series browser automation
- Shared audio/video helpers (tag handlers, notifications, ffmpeg/probe/tags, `remove_diacritics`, `setup_logging`) live in the sibling `common-av-codebase` package (`common_av`)
- `Data/artists.json` - Greek artists database (exported from Trello)
- `Tests/` - Pytest tests and E2E test framework
- `Utils/` - Remaining utility scripts (`main-fetch-mail-urls.py`, `main-suggest-boost.py`, `main-get-artists-from-trello.py`) — documented in [README-Utils.md](README-Utils.md). The audio/dedupe/qBittorrent utilities moved to the sibling `av-utils` project.
- `Tests-Standalone/` - Standalone test scripts and utilities
- `Docs/` - Documentation files
- `Beta/` - Experimental features (excluded from global changes)

## Automatic Format Fallback

The tool automatically handles videos where preferred formats are unavailable:

- **Video downloads**: Tries multiple format combinations (MP4+M4A → any video+audio → best available)
- **Audio downloads**: Falls back to best available audio format
- **Silent operation**: Format errors are suppressed; only shows error if no format works at all
- **No user action required**: The fallback happens automatically without any configuration

This eliminates confusing "Requested format is not available" error messages while still downloading successfully using alternative formats.

## Open Issues

### ERTFlix capture script (`JS-files/capture-working-play-click.js`)

Found in a code review; not fixed yet. The script is the manual fallback: `main-ertflix-series.py`
captures the token URL itself and does not use it. Line numbers are as of script VERSION
`2026-11-24-1851`.

- **High — `fetch`/XHR calls made with a `Request` or `URL` object are not seen** (the `fetch` wrapper,
  lines 134–136; the `XMLHttpRequest.prototype.open` wrapper, lines 204–205). Both check the URL only
  when it is a string. ERTFlix passes strings today; if that changes, nothing is captured (no
  clipboard copy, no summary). Fix: turn the argument into a string first (`.url` for a `Request`,
  `.href` for a `URL`).
- **High — pasting the script twice stacks two active copies** (re-run check, lines 32–38). A
  second run only warns: it wraps the already-wrapped `fetch`/`open` and adds a second click listener,
  so every request is logged twice and two summaries/files are produced. Reloading the page clears
  it. Fix: on a re-run, stop with a "reload the page" message, or reuse the first copy's wrappers.
- **Medium — `window.__enableCapture()` does not cancel a pending summary timer** (`enableCapture`,
  line 545). It clears `summaryTimeoutId` without `clearTimeout`, so the old timer still fires and a
  new click schedules another: two summaries and two files.
- **Medium — click handler throws on an image with an empty `src`** (lines 360–361). `img[src]`
  matches `src=""`; with no `data-src`, `imgSrc` is `null` and `.match()` throws, so the title is not
  recorded and no summary is scheduled.
- **Medium — the token/video handling is duplicated** in the `fetch` and XHR wrappers (about 60
  identical lines each); move it into one helper.
- **Low — a live/unknown duration prints `Infinityh NaNm`** (line 310): `isNaN(Infinity)` is false;
  use `Number.isFinite`.
- **Low — stale text**: the header (line 7) still says "the MAIN page with all 32 episodes", and the
  printed download command (lines 167–168, 236–237) uses Bash `export` and `python main-yt-dlp.py
  --only-audio`, not the current `./main-yt-dlp.py` / `--ertflix-program` or PowerShell syntax.
- **Low — the episode-ID pattern `/ERT_[A-Z0-9_]+/` has no `-`** (lines 69, 361), so IDs such as
  `ERT_PS052344-0040` are cut short; the Python scraper uses `[A-Z0-9_-]`.
- **Low — the URL-change monitor polls every 100 ms for the life of the page** (line 55), until
  `window.__stopUrlObserver()` is called.

## License

This project is for personal use.
