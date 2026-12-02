# CLAUDE.md

Shared rules for the sibling audio/video repos (environment, conventions, working rules):
@../AGENTS.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based YouTube downloader and media processing tool that uses `yt-dlp` for downloading videos/audio and processes metadata with special focus on Greek music. The tool can:

- Download YouTube videos/playlists as MP4 files
- Download ERTFlix (Greek public broadcaster) programs using token API URLs
- Extract audio as MP3, M4A, and/or FLAC with embedded metadata and thumbnails
- List a video's chapters and export a segments CSV for the losslesscut-csv split workflow
- Process audio tags to identify and set Greek artists
- Handle subtitle downloads in multiple languages (Greek, English, Hebrew)
- Sanitize filenames for multiple languages (English, French, Turkish, Greek, Hebrew)

## Core Architecture

The codebase follows a modular function-based architecture:

### Main Entry Points
- `main-yt-dlp.py` - Primary CLI tool for downloading and processing YouTube content
- `main-ertflix-series.py` - Interactive ERTFlix series browser (Playwright + Chromium): picks program (menu, or a URL) → season → episode via arrow-key/number menus, numbers episodes from the page's own API data (official numbers + broadcast dates), captures the token API URL when Play is clicked, and hands off to `main-yt-dlp.py --ertflix-program`
- `webapp-yt-dlp.py` - Local NiceGUI web app that wraps `main-yt-dlp.py`: exposes curated run-config presets as an editable browser form, shells out to the driver (or `run-linters.py`) as a subprocess, and streams output to a log. Code lives in the `webapp/` package; it has its own `VERSION` (`webapp/__init__.py`), `webapp/CHANGELOG.md`, and `webapp/README.md`. See the "Web App" section below.

### Utility Scripts (`Utils/`)
- `main-fetch-mail-urls.py` - Mail Link Fetcher: scan the `GMAIL_PARAMS` Gmail inbox (IMAP, App Password) for mails from allowed senders whose body (signature + inline-forward header dropped; attached forwards checked each) is one FB/YT link; label `yt-queue`, download via `main-yt-dlp.py` (unknown flags forwarded), relabel `yt-done`. `--dry-run` still writes `yt-queue/dl-candidates-<ts>.txt`; `--url-file` downloads a URL file. Logs a Scan summary before the downloads and a Download summary after; `main-yt-dlp.py` output is hidden (failure tail only) unless `--verbose`; runs `gate_on_linter_freshness()` itself once, then every child gets `LINTER_GATE=off`. Logic in `funcs_utils/mail_urls.py`
- `main-suggest-boost.py` - Loudness Boost Suggester: measure a URL's loudness and suggest an `FFMPEG_OPTS` boost (coupled to the download pipeline)
- `main-get-artists-from-trello.py` - Convert Trello board data to artist JSON (regenerates `Data/artists.json` for the main pipeline)
- `install-git-hooks.py` - Enable/disable the git pre-commit hook via `core.hooksPath` (see the Linting section)

> The audio-conversion, volume-boost, Dolby-Vision, Greek-singles duplicate, copy-tags-to-video, and qBittorrent utilities (and their `funcs_check_greek_singles/`, `funcs_copy_tags_to_video/`, `funcs_for_audio_utils/`, `funcs_for_qb_notify/` support packages) were moved to the sibling **`av-utils`** project (`../av-utils`) on 2026-06-05.

### Core Function Modules and Packages

The codebase uses a modular package-based architecture. Shared audio/video helpers (tag handlers, notifications, ffmpeg/probe/tags, `remove_diacritics`, `setup_logging`) live in the sibling `common-av-codebase` package (`common_av`).

**Packages:**

- `funcs_for_main_yt_dlp/` - Main script helpers
  - `_download_common.py` - Shared `DownloadOptions` dataclass, helpers, progress state
  - `download_video.py` - Video download (`run_yt_dlp`, `VIDEO_FORMAT_FALLBACKS`)
  - `download_audio.py` - Audio extraction (`extract_single_format`, `extract_audio_with_ytdlp`)
  - `audio_processing.py` - Audio tag processing coordination
  - `file_organization.py` - File organization and sanitization
  - `external_tools.py` - External tool path detection (ffmpeg, yt-dlp)
  - `url_validation.py` - URL validation and input handling
  - `utilities.py` - General utilities (time formatting, session ID)
  - `ertflix_token_handler.py` - ERTFlix token URL resolution

- `funcs_video_info/` - Video information (6 modules, 962 lines)
  - `metadata.py` - Video metadata retrieval using yt-dlp
  - `chapters.py` - Chapter detection, display, and CSV generation
  - `url_validation.py` - URL validation and timeout determination
  - `url_extraction.py` - URL extraction from text and ODF documents
  - `chapter_extraction.py` - Video chapter detection and processing
  - `composer_extraction.py` - Composer extraction from Greek video descriptions

- `funcs_utils/` - General utilities
  - `string_sanitization.py` - String/filename sanitization and Greek text handling (`remove_diacritics` re-exported from `common_av.text`)
  - `file_operations.py` - File organization and sanitization
  - `yt_dlp_utils.py` - yt-dlp specific utilities (error detection, cookies)
  - `security.py` - Security helpers for subprocess calls
  - `artist_search.py` - Greek artist name matching and search variants
  - `media_url.py` - YouTube/Facebook video-URL matching + Gmail-redirect unwrapping (`is_media_url`, `extract_media_url`, `unwrap_google_redirect`), shared by the webapp clipboard watcher and the mail fetcher
  - `mail_urls.py` - Self-sent mail classifier + Gmail `X-GM-LABELS` helpers for `Utils/main-fetch-mail-urls.py`
  - `__init__.py` - also re-exports `setup_logging` from `common_av.log_config` (the public `funcs_utils` names are unchanged)

- `funcs_audio_processing/` - Audio tag processing
  - `__init__.py` - Dispatch dict (`_HANDLER_MAP`) + `set_artists_for_format()` / `set_chapter_tags_for_format()` + backward-compat aliases (tag handlers imported from `common_av.tag_handlers`)
  - `unified.py` - Unified audio tag processing across formats
  - `common.py` - Common audio tag processing functions

- `funcs_ertflix_automation/` - ERTFlix series browser automation (see the ERTFlix section)

### Data Files
- `Data/artists.json` - Greek music artists database (~17KB)
- `Data/trello - greek-music-artists.json` - Raw Trello export (~1.7MB)

## Key Dependencies

The project requires:
- `yt-dlp` executable
  - **Windows**: Expected at `~/Apps/yt-dlp/yt-dlp.exe`
  - **Linux**: Must be in `$PATH`
- `ffmpeg` executable
  - **Windows**: Expected at `~/Apps/yt-dlp/ffmpeg.exe`
  - **Linux**: Must be in `$PATH`
- Python packages: `mutagen`, `yt-dlp` (imported as module), `arrow`, `emoji`, `inflect` (English pluralization, via `common_av.text`)

## Common Commands

> **Script invocation:** Entry-point scripts carry a `#!/usr/bin/env python3` shebang and are
> executable, so they are invoked directly as `./script.py …` (not `python3 script.py …`). The
> shebang resolves `python3` from PATH, so after activating the shared venv it points at the venv
> interpreter. Activate the venv first — the shebang only selects the interpreter, it does not load
> the venv's site-packages — and keep the `./` prefix, since `.` is not on `PATH`.

### Running the Main Tool
```bash
# Download video only
./main-yt-dlp.py "https://youtube.com/watch?v=..."

# Download with audio extraction (default: M4A)
./main-yt-dlp.py --with-audio "https://youtube.com/playlist?list=..."

# Download with specific audio format (mp3, m4a, or flac)
./main-yt-dlp.py --only-audio --audio-format m4a "URL"

# Download with multiple audio formats (comma-separated)
./main-yt-dlp.py --only-audio --audio-format mp3,m4a,flac "URL"

# List chapters and create the segments CSV (downloads full video, then stops)
./main-yt-dlp.py --list-chapters manual "https://youtube.com/watch?v=..."

# With subtitles
./main-yt-dlp.py --with-audio --subs "URL"

# With custom title, artist, and album (single videos only)
./main-yt-dlp.py --only-audio --title "Custom Title" --artist "Artist Name" --album "Album" "URL"

# Interactive prompts for metadata (use 'ask' or 'prompt')
./main-yt-dlp.py --only-audio --title ask --artist prompt "URL"

# Date tag (YYYY-MM-DD, validated with arrow; written via --parse-metadata into meta_date)
./main-yt-dlp.py --title "My Show S01E01" --date 2023-12-09 "URL"

# Verbose logging with URL debugging (WARNING: may expose Slack webhook)
./main-yt-dlp.py --verbose --show-urls --only-audio "URL"

# ERTFlix program download (video only, uses token API)
export YTDLP_USE_COOKIES=firefox
./main-yt-dlp.py --ertflix-program "https://api.ertflix.opentv.com/..."
```

### ERTFlix Interactive Series Browser (`main-ertflix-series.py`)

Top-level CLI that collapses the manual DevTools-console-paste dance into a single command. Asks for the program (or takes a series URL), drives Chromium via Playwright to its ERTFlix page, scrapes seasons + episodes, lets the user pick via arrow-key/number menus, captures the token API URL when Play is clicked, then hands off to `main-yt-dlp.py --ertflix-program` as a subprocess.

**Setup (one time):**
```bash
source ../.venv-av-linux/bin/activate  # Windows: ..\.venv-av-windows\Scripts\activate
pip install -r requirements.txt        # installs playwright, questionary, rich
python -m playwright install chromium  # downloads Chromium under ~/.cache/ms-playwright
```

**Usage:**
```bash
# Program menu → season → episode, then download (unknown flags forward to main-yt-dlp.py)
./main-ertflix-series.py --only-audio --audio-format mp3

# Known program name skips the menu; sets --title "Parea S03E02" and NOTIF_MSG to the same string
./main-ertflix-series.py --program Parea --only-audio --audio-format mp3

# Any series by URL (the URL is the first http(s):// argument, anywhere on the line)
./main-ertflix-series.py "https://www.ertflix.gr/#/details/ERT_DS018967_E0" --program "To Alati tis Gis"

# Print would-be hand-off command (shlex.join quoting), then wait for Enter
./main-ertflix-series.py --program Parea --dry-run --only-audio

# Save every JSON response the page receives to Logs/ertflix-api-<ts>.jsonl
./main-ertflix-series.py --log-api --dry-run

# Dump rendered DOM + selector probes to Logs/ for diagnosis
./main-ertflix-series.py --program Parea --debug-dom
```

**Flags:**
- `series_url` (optional) — taken out of argv before argparse as the first `http(s)://` token. An optional positional would swallow a forwarded flag's value (`mp3` in `--audio-format mp3`).
- `--program <name>` — program label prepended to the `S<NN>E<NN>` formatter. Accepts Greek. Without a URL, a known name (case-insensitive) opens that program and skips the menu.
- `--profile-dir <path>` — Chromium persistent user-data dir (default `.ertflix-profile/`, gitignored).
- `--headless` — run Chromium without a visible window (default is headed so the user can log in).
- `--debug-dom` — dump `Logs/ertflix-debug-<ts>.html` and exit before episode selection.
- `--debug-dom-player` / `--get-info` — dump the player DOM / extract the player's episode-info popup.
- `--token-timeout <float>` — seconds to wait for the token URL after clicking Play (default 10).
- `--log-api` — append every JSON response (URL, status, body) to `Logs/ertflix-api-<ts>.jsonl`. The file holds account/profile/session-token responses too — keep it local.
- `--dry-run` — log the hand-off argv + env overrides instead of invoking the subprocess.

**Behavior notes:**
- **Program list** (`programs.py`): `KNOWN_PROGRAMS` in menu order — Parea, To Alati tis Gis, Nykhta Stasou (last: its seasons ended). Each `Program` has `label` (title / `NOTIF_MSG`), `display_name` (Greek, shown in the menu), `url`, and `oldest_first` (the page's episode order: Parea `False`, To Alati tis Gis `True`, Nykhta Stasou `None` = unknown). `resolve_program()` returns `(url, label, oldest_first)`.
- **Official numbers + dates from the page's API data** (`api_metadata.py`): a `page.on('response')` hook (always on, installed before `open_series()`) feeds `ApiMetadataStore` with three `api.ertflix.opentv.com` endpoints — `/metadata/delivery/ERT/vod/series` (seasons: ref, `SeasonNumber`, `Title`), `/metadata/v1/series/<ref>/mediacard` (each season's newest 5–10 episodes, loaded with the page) and `/metadata/delivery/v2/ERT/vod/editorials` (every episode of a **clicked** season; wins over the mediacard). Episode cards match by id, then by normalized title (mediacard `E5 ‧ ` prefix stripped); a title shared by two episodes (Parea's two `Holiday Special`) matches by id only. Matched episodes take `EpisodeNumber` and the broadcast date (`period.start` / `broadcast.start`, UTC epoch → `Europe/Athens`). Don't use `Year` (wrong on some episodes) or `created` (catalogue upload date). `ReverseSortOrder` does not predict the page order (it is `false` on both newest-first and oldest-first pages).
- **Season numbers**: official `SeasonNumber` when every button label is found in the data (`Season 10` ↔ `Season 10`, `Season 2026 - 2027` ↔ `2026 - 2027`); otherwise from the labels — a number in the label (`Season 11` → 11), or year labels by rank (oldest = 1). Labels are normalized first (`Season Season 10` → `Season 10`; the page has two elements per season). `Season.index` is the displayed number (title `S<NN>`); `Season.official_number` is the API's number per season (None when that season is not in the data) and is what episode matching filters on — never pass `index` as the official number.
- **Fallback episode numbering** (episodes not in the data): by page position using the program's `oldest_first`; when that is `None`, rising `Episode N` titles mean oldest first, else newest first.
- **Episode numbers are unique** (`_make_numbers_unique`): the menus select by number, so matched episodes claim their official numbers first and any episode whose number is taken moves to the next free number above the highest, with a warning. Don't let duplicates through — the numbered fallback can then not reach one of them.
- **API parsing skips bad entries one at a time** (`_PARSE_ERRORS` caught per season/episode), so one malformed entry does not drop the rest of a response.
- **Episode table**: `#`, `Date`, `Duration`, `Title`, `Description`, in the site's order. Its title states the order from the broadcast dates: `Newest first`, `Oldest first`, or `Episode dates unknown, order same as on the site` (`describe_episode_order`).
- Episodes are identified by the Play-button's `aria-label` (the title shown in the UI) and, when the card image has one, the `ERT_…` id; the scrape de-duplicates by id, falling back to title.
- After the page loads, the script pauses and notifies the user that now is the time to switch the page language in the browser if desired, before pressing Enter to continue scraping.
- **Menus** (`cli_prompts.py`): questionary runs in a one-worker `ThreadPoolExecutor` — Playwright's sync API keeps an asyncio loop running in the main thread, and prompt_toolkit raises `asyncio.run() cannot be called from a running event loop` there. `_customize_menu()` caps the list at the terminal height (it scrolls), makes Up/Down stop at the ends (no wrap-around), adds PgUp/PgDn/Home/End, and digit keys (digits within 1 s form one number) that move the highlight to that item (`_typed_key`: a combination with no item keeps the highlight and starts over — falling back to the last digit turned `10` into `0` = Quit); `q`/`0` → Quit, `s` → Back to seasons. When an item is numbered 0, `0` selects it and Quit is `q. Quit` only (`_quit_label`; `_label_keys` lets the first label win, and the fallback checks numbers before `0`). No type-to-filter: questionary refuses it together with its j/k keys, and digits are used for numbers.
- `Selected SxxEyy: <title>` is logged right after the episode is picked.
- **Date tag**: when the episode's broadcast date is known, `_execute_handoff()` prepends `--date <YYYY-MM-DD>` to the pass-through args (unless the user already forwarded `--date` or `--date=…`). `main-yt-dlp.py --date` (`get_custom_date()`, `DownloadOptions.custom_date`) becomes `--parse-metadata '<date>:(?P<meta_date>.+)'` in `_append_common_flags()`, which `--embed-metadata` writes as the date tag (video and audio). The shared M4A/FLAC handlers only shorten 8-digit `YYYYMMDD` dates, so `YYYY-MM-DD` is kept; VLC displays only the year.
- After the hand-off (or the dry-run output) the script waits for Enter (`_wait_for_enter()`), so the terminal window stays open.
- `discover_episodes` polls a single `page.evaluate(...)` snapshot until the set of hydrated titles stabilizes for several rounds — captures all 25–30 cards even when Angular renders them in bursts.
- The token interceptor uses `page.on('request', ...)` (observational). Do NOT use `page.route()` — blocking the request prevents ERTFlix from generating a valid `content_URL`.
- `ensure_authenticated()` detects a redirect to `#/landing` or `#/login` and pauses so the user can sign in inside the headed window, then re-navigates and waits for `.asset-card`.
- When the console can't host `prompt_toolkit` (e.g. PyCharm Run console → `NoConsoleScreenBufferError`), falls back to a plain numbered `input()` prompt. The displayed numbers match the Rich table (not list position).
- `NOTIFICATIONS=ALL` is always set in the subprocess environment. `NOTIF_MSG` is set only when a program label is known (`--program` or the menu).

**Package layout (`funcs_ertflix_automation/`):**
- `programs.py` — `Program` dataclass, `KNOWN_PROGRAMS`, `find_program`, `resolve_program`.
- `api_metadata.py` — `ApiEpisode`, `ApiMetadataStore` (official season/episode numbers + broadcast dates from the page's API responses).
- `browser_session.py` — Playwright lifecycle, persistent-context launch, token request interceptor, authentication-redirect detection, `install_response_hook()` (feeds `self.metadata`; `--log-api` file).
- `season_scraper.py` — `Season` dataclass, `discover_seasons`, `select_season`, season-button selectors, label normalization.
- `episode_scraper.py` — `Episode` dataclass (with `broadcast`), `discover_episodes`, `describe_episode_order`, `dump_debug_dom`, DOM polling helper.
- `player_scraper.py` — `click_episode_play`, `extract_player_info`, info-dialog selectors.
- `cli_prompts.py` — Rich tables + questionary selects (worker thread, `_customize_menu`) with numbered-input fallback. `pick_program` / `pick_season` / `pick_episode`.
- `handoff.py` — subprocess hand-off to `main-yt-dlp.py`; accepts `env_overrides` merged on top of `os.environ`.
- `errors.py` — exception hierarchy (`ErtflixAutomationError`, `BackToSeasons`, `TokenCaptureTimeout`, `NoSeasonsOrEpisodesFound`, `BrowserLaunchFailed`).

**Tests:** `Tests/test_ertflix_automation.py` (61 pytest tests — argv builder, argument parsing, program list, pickers + menu keys, season/episode numbering, API metadata against trimmed JSON fixtures in `Tests/fixtures/ertflix-api/`, order label, review-fix regressions, token-URL fragment).

### ERTFlix Support (manual token URL flow)

The tool supports downloading from ERTFlix (Greek public broadcaster) using token API URLs:

**Token URL Resolution:**
- ERTFlix uses token API URLs that contain the actual playback URL as a parameter
- The script automatically extracts and decodes the `content_URL` parameter
- No API calls needed - simple URL parsing and decoding

**Usage:**
```bash
# Capture token URLs using browser console script
# (See JS-files/capture-working-play-click.js)

# Set browser cookies for authentication
export YTDLP_USE_COOKIES=firefox  # or chrome

# Download ERTFlix program (video only)
./main-yt-dlp.py --ertflix-program "TOKEN_URL"

# Download audio only
./main-yt-dlp.py --only-audio "TOKEN_URL"
```

**Browser Scripts:**
- Production script in `JS-files/`:
  - `capture-working-play-click.js` - Captures token API URLs from Play buttons with concise summary
- Obsolete scripts in `JS-files-diag/`:
  - `obsolete-extract-ertflix-urls.js` - Outdated (site changed)
  - `obsolete-extract-parea-urls-v4.js` - Outdated (site changed)
- Diagnostic scripts in `JS-files-diag/` (for debugging)

**Capture Script Features (`capture-working-play-click.js`):**
- **Automatic concise summary**: After 3 seconds, displays title, duration, and deduplicated URLs
- **Clipboard copy**: Token API URL automatically copied to clipboard when captured
- **File download**: Summary auto-saved to Downloads folder as `concise-summary-YYYY-MM-DD-HHMMSS.txt`
- **Video metadata**: Captures title from Play button and duration from video player
- **URL tracking**: Records all URLs in order with type labels (TOKEN_API, SHAKA_PLAYER, VIDEO_RELATED)
- **Duplicate prevention**: Prevents multiple summaries from multiple Play button clicks
- **Capture control**: Automatically stops URL capturing after summary to prevent console clutter
- **Manual control functions**:
  - `window.__printUrlSummary()` - Print summary again
  - `window.__printUrlSummary(true)` - Force reprint summary
  - `window.__enableCapture()` - Re-enable URL capturing
  - `window.__disableCapture()` - Stop URL capturing
- **Debug output**: Instance ID tracking and state change logging for troubleshooting
- **Multi-instance detection**: Warns if script is pasted/run multiple times

**Usage Instructions:**
1. Navigate to ERTFlix video page (e.g., `https://www.ertflix.gr/#/details/ERT_PS054741_E0`)
2. Open DevTools (F12) — DevTools must **not change the width** of the main window. Use the ⋮ menu in DevTools > Dock side and choose **"Dock to bottom"** or **"Undock into separate window"**. Docking to the left or right side narrows the main window below ERTFlix's responsive breakpoint and replaces the episode page with a "use the mobile app" screen. Applies to both Chrome and Firefox.
3. Go to the Console tab and clear it (Firefox: trash icon, Chrome: circle with diagonal line)
4. Paste the script and press Enter
5. Click any Play button
6. Wait 3 seconds for automatic summary
7. Token URL is in clipboard, summary file in Downloads folder

**Main Script Features:**
- `--ertflix-program` flag: Download video only (ignores audio flags)
- Automatic token URL detection and resolution
- CDN-independent timeout (1.5 hours based on original ERTFlix domain)
- Browser cookie support via `YTDLP_USE_COOKIES` environment variable

**Token URL Format:**
```
https://api.ertflix.opentv.com/urlbuilder/v1/playout/content/token?
  content_id=DRM_PS027282_DASH&
  type=account&
  content_URL=https%3A%2F%2Fert-ucdn.broadpeak-aas.com%2F...%2Findex.mpd
```

The script extracts the URL-encoded `content_URL` parameter, which contains the actual CDN playback URL.

### Web App (`webapp-yt-dlp.py` + `webapp/`)

A local NiceGUI browser UI that wraps `main-yt-dlp.py`. It exposes a curated subset of the project's
PyCharm run configurations as editable presets, builds the equivalent argv + env, shells out to the
driver (or `run-linters.py`) via `asyncio.create_subprocess_exec`, and streams the live output into a
log. The driver scripts are never modified — the app only drives them as subprocesses. Full details
(presets, config keys, architecture) are in `webapp/README.md`.

```bash
source ../.venv-av-linux/bin/activate   # nicegui is in [project.dependencies] + requirements.txt
./webapp-yt-dlp.py                       # then open http://localhost:8081
./webapp-yt-dlp.py --port 9000           # or WEBAPP_PORT=9000; precedence: CLI > env > config.json > 8081
```

Key facts when working on it:
- **Own version**: `webapp/__init__.py` `VERSION` (independent of `main-yt-dlp.py`), shown in the page header. Changelog: `webapp/CHANGELOG.md`.
- **Port 8081** (8080 is the sibling `losslesscut-csv` web app). Non-secret settings in `webapp/config.json`; NiceGUI `storage_secret` from the gitignored `git_excluded.py`.
- **Listens on loopback**: `DEFAULT_HOST` (`webapp/config.py`) and `webapp/config.json` are both `127.0.0.1`. The form builds argv for `main-yt-dlp.py`, so LAN exposure is opt-in — `--host 0.0.0.0`, `WEBAPP_HOST`, or the config key (precedence: CLI > env > config.json > default). Binding `0.0.0.0` also made NiceGUI's startup banner print one URL per network adapter (Hyper-V/WSL vEthernet, APIPA link-local), almost none reachable; the `--native` window loads `localhost` either way.
- **Cookie default is `none`**: `webapp/config.json` sets `"cookies": "none"` explicitly, so no run carries browser cookies unless the **Cookies** dropdown asks for them. `none` is passed to the driver as `YTDLP_USE_COOKIES=none` (not left unset), so it also turns off the driver's Facebook-on-Windows Firefox default. A *blank* value falls back to `_platform_default_cookies()` — `firefox` on native Windows, `none` on WSL/Linux/macOS (the Windows Firefox profile is unreachable there).
- **Exit and Abort take platform-specific routes**: in `--native` mode Exit destroys the webview window and lets NiceGUI's watcher hard-exit (`app.shutdown()` drains a websocket whose peer is already gone and raises `LocalProtocolError` out of `ui.run()`); Abort kills the whole process tree — `killpg` on POSIX (the driver gets `start_new_session`), `taskkill /T /F` on Windows — so the driver's yt-dlp child is not orphaned.
- **Module split**: UI-free, unit-tested core (`config.py`, `presets.py`, `runner.py`, `validate.py`, `ansi.py`) imports no nicegui; the nicegui shell (`form.py`, `app.py`) does. Tests: `Tests/test_webapp.py` (no NiceGUI runtime).
- **Clipboard watcher** (`services/clipboard_watcher.py`): the Start/Stop-watching buttons show **only for `YT-DLP-prompt` presets** (the URL-prompting group, via `is_prompt_preset` / `FormView.current_is_prompt`); the quick `YT-DLP-presets` **pre-fill their hardcoded playlist URL** and the linters take no URL, so both hide the buttons. `is_media_url` (`funcs_utils/media_url.py`) matches YouTube (video / playlist / `youtu.be` / `shorts` / `music.youtube.com`) **and Facebook video** links (`watch?v=`, `<page>/videos/`, `video.php?v=`, `reel/`, `share/v|r/`, `fb.watch`); `extract_media_url` first unwraps the `google.com/url?q=…` redirect that Gmail puts around copied links. A media URL already on the clipboard is delivered immediately on 'Start watching' (copy-first flow). The clipboard is read from the OS (not the browser) via pyperclip; `Tests-Standalone/main-clipboard-probe.py` diagnoses interception misses. **Disabled under WSL** (`is_wsl()` in `config.py` gates both button visibility and the poll timer — the Windows clipboard bridge is unreliable from the running server); active on Windows and native Linux, though **native Linux is untested** (see `webapp/README.md` "Known issues").
- **Output log renders colour**: the linter subprocess is launched with `FORCE_COLOR=1` + `COLUMNS=120` and every Run-Linters preset passes `--batch` (skips the freshness upgrade-script prompt, which the browser can't answer); `webapp/ansi.py` converts the ANSI/emoji output to HTML for the monospace log. **The ANSI palette is theme-dependent** — `DARK_PALETTE` / `LIGHT_PALETTE` chosen via `palette_for(dark=…)`, because SGR 30 (black) and 97 (bright white) are invisible on whichever background matches them; every entry clears 4.5:1 on its background, and `Tests/test_webapp.py` asserts that. Log lines are **queued and flushed every 100 ms** as one element (`_AnsiLog` in `app.py`), not rendered per line.
- The interactive ERTFlix series browser is intentionally **not** exposed (its headed-Chromium / arrow-key flow can't run headless).

### Testing Individual Components
The project has three categories of tests:

**Pytest tests** (in `Tests/` directory):
```bash
pytest Tests/                                    # Run all pytest tests (325 tests)
pytest Tests/test_main_ytdlp.py                  # Main script tests (37 tests)
pytest Tests/test_security_measures.py           # Security tests (20 tests)
pytest Tests/test_ertflix_token_handler.py       # ERTFlix token handler tests (10 tests)
pytest Tests/test_ertflix_automation.py          # ERTFlix automation tests (61 tests)
pytest Tests/test_notifications.py               # Notification tests (35 tests)
```

**End-to-end tests** (in `Tests/` directory):
```bash
./Tests/e2e_main.py           # Interactive E2E test runner
./Tests/e2e_main.py --resume  # Resume from saved state
```

**Standalone test scripts** (in `Tests-Standalone/` directory):
```bash
./Tests-Standalone/main_greek_search.py   # Test Greek text search functionality
./Tests-Standalone/find-artists-main.py   # Test artist detection in strings
```

### Updating Artist Database
When the Trello board is updated:
```bash
./Utils/main-get-artists-from-trello.py
```

## Output Structure

- `yt-videos/` - Downloaded MP4 video files
- Downloaded audio files, one top-level directory per format (constants in `project_defs.py`):
  - `yt-audio/` - M4A files (the default format → primary audio dir; `AUDIO_OUTPUT_DIR_M4A`)
  - `yt-audio-mp3/` - MP3 files (lossy, ID3v2 tags; `AUDIO_OUTPUT_DIR_MP3`)
  - `yt-audio-flac/` - FLAC files (lossless, Vorbis Comments; `AUDIO_OUTPUT_DIR_FLAC`)
  - Legacy `yt-audio-m4a/` from before the m4a-default remap is left as-is (no migration)
- `yt-queue/` holds the `dl-candidates-<timestamp>.txt` URL lists written by `Utils/main-fetch-mail-urls.py` (gitignored)
- `yt-chapters/` holds the segments CSV (`segments-hms-full.txt`) created by `--list-chapters`

## Audio Tagging System

The project uses a strategy pattern for handling different audio formats:

### Tag Handler Classes
- **MP3TagHandler**: Uses `mutagen.id3` for ID3v2 tags
  - Original filename stored in TENC (Encoded by) tag
  - Standard tags: TIT2, TPE1, TALB, TPE2, TDRC, TCON, COMM, APIC

- **M4ATagHandler**: Uses `mutagen.mp4` for MP4/iTunes atoms
  - Original filename stored in ©lyr (Lyrics) tag
  - Standard tags: ©nam, ©ART, ©alb, aART, ©day, trkn, covr
  - Auto-converts YYYYMMDD date format to YYYY

- **FLACTagHandler**: Uses `mutagen.flac` for Vorbis Comments
  - Original filename stored in ENCODEDBY tag
  - Standard tags: TITLE, ARTIST, ALBUM, ALBUMARTIST, DATE, COMMENT, TRACKNUMBER, ENCODEDBY
  - Picture block for album art
  - Auto-converts YYYYMMDD date format to YYYY
  - Copies PURL to COMMENT field for consistency with MP3/M4A

### Output File Naming

`_build_output_template()` (`funcs_for_main_yt_dlp/_download_common.py`) names single-video
downloads. Three rules shape the name, and one length budget bounds it:

- `_strip_engagement_prefix()` removes Facebook's engagement-count title prefix
  (`ENGAGEMENT_PREFIX_PATTERN` in `project_defs.py`): one or more `<count> <counter><sep>` groups at
  the start, in any order (`17K views · 376 reactions |`, `15K reactions · 3.2K shares |`,
  `31 reactions |`). The counter must be in the closed list `ENGAGEMENT_COUNTER_TYPES`
  (`view`/`reaction`/`share`, optional plural `s`) — extend it there; any other word (`3 Likes …`,
  `40 comments`) ends the prefix. Accepted trade-off: a genuine `3 Views of Mount Fuji` loses
  `3 Views`. It runs **before** `sanitize_string()`, so the length cut applies to real title
  text, and **before** the generic-title check, so `17K views · 3 reactions | Video` still counts as
  generic.
  The same pattern goes to yt-dlp as `--replace-in-metadata title <pattern> ''` (skipped when
  `--title` is given, whose `.+` rule already overwrites the field) so the embedded title tag is
  cleaned too — and being a `pre_process` rule, it also cleans a playlist's `%(title)s` name.
  yt-dlp does **not** shorten the title: Greek-artist detection (`set_artists_in_audio_files()`,
  `funcs_audio_processing/unified.py`) reads the Title tag after the download and must see it whole.
  `_cut_long_title()` cuts it to `MAX_TITLE_TAG_LENGTH` (64) right after detection, and
  `cut_title_tags_in_videos()` (called from `main()` after the rename pass) applies the same cut to
  the `.mp4` files, so a video and its audio carry the same title. Both scan the whole folder, so
  older files there are cut too.
- Titles in `GENERIC_VIDEO_TITLES` (`video`, `untitled`, `na`, `reel`, `watch`, …) identify no
  particular video — Facebook reports `Video` for every clip — and are replaced with
  `<uploader> <upload date>` (uploader missing → title; date missing/unparsable → omitted).
- `_unique_output_stem()` appends the video id when the base name is already taken in the output
  folder (case-insensitive, any extension); a `-2`/`-3` suffix covers sources with no id.

The third rule matters because yt-dlp does **not** overwrite an existing target: it logs
`has already been downloaded`, keeps the old media, and runs the Metadata + EmbedThumbnail
postprocessors on it — producing a file whose audio and cover art come from two different videos.
The check cannot tell "same video" from "different video, same name", so the first re-download of a
video is saved as `<name> <id>`; later re-downloads reuse that name and are skipped. Playlists keep
yt-dlp's own `%(title)s` template.

**Length budget.** `sanitize_string()` caps a full file name, extension included, at
`MAX_FILENAME_LENGTH` (64, `project_defs.py`), and the post-download pass
(`sanitize_filenames_in_folder()`) runs it on every file. A download's base name is therefore capped
by `_fit_stem()` at `MAX_OUTPUT_STEM_LENGTH` (64 − `len('.flac')` = 59) *before* the collision check,
and an id / `-N` suffix is added by shortening the title part so the suffix stays whole. The
post-download pass then never shortens a download's name. Without this, the pass cut a 64-char stem
to 60: the collision check looked for a name that wasn't on disk, and the suffix was cut back off.

### `--parse-metadata` Direction (gotcha)

`--parse-metadata FROM:TO` reads **FROM** and stores the result into **TO** — the halves are not
interchangeable. `'artist:%(uploader)s'` means "read artist, write it into uploader", which is the
reverse of what it looks like: when the source has no artist field, the FROM template renders as the
literal `NA`, overwrites `uploader`, and yt-dlp's artist→uploader fallback chain then embeds `NA` as
the artist. Use the idiom the codebase already applies for composer and album artist instead — FROM
is a template rendering the wanted value, TO is a regex capturing it into a `meta_` field:

- `'%(artist)s:(?P<meta_artist>.+)'` / `'%(uploader)s:(?P<meta_artist>.+)'` — artist sources
- `'N/A:(?P<meta_artist>.+)'` (`UNKNOWN_ARTIST` in `download_audio.py`) — nothing credited, marks
  the file for manual tagging rather than leaking Facebook's `NA`
- `':(?P<meta_album_artist>)'` — force Album Artist empty for the dupe-staging workflow

### Processing Pipeline
1. Download audio with yt-dlp (basic metadata embedded)
2. Organize files by format into subdirectories
3. Sanitize filenames for Greek/English/Hebrew text
4. Detect Greek artists from database (~100 artists)
5. Update audio tags with detected artists and original filename
6. For chapter files: Set track numbers and album tags

## Format Fallback System

The download functions implement automatic format fallback to handle videos where preferred formats are unavailable:

### Video Downloads
- Tries formats in sequence: `bestvideo[ext=mp4]+bestaudio[ext=m4a]` → `bestvideo+bestaudio` → `best` → `bv*+ba/b`
- Format errors are suppressed (logged at DEBUG level only)
- Only shows error if ALL format options fail

### Audio Downloads
- Uses `bestaudio/best` with automatic fallback
- Format errors are silently handled

### Key Components
- `is_format_error()` in `funcs_utils/yt_dlp_utils.py` - Detects format-related errors
- `VIDEO_FORMAT_FALLBACKS` in `funcs_for_main_yt_dlp/download_video.py` - List of formats to try
- `_SilentLogger` in `funcs_video_info/metadata.py` - Suppresses yt-dlp library error output
- `--no-warnings` and `--ignore-config` flags added to yt-dlp commands

## Greek Text Processing

The codebase has specialized handling for Greek text:
- Diacritic removal for search matching
- Filename sanitization for Greek, English, Hebrew characters
- Artist name variants generation (supports different name orders and abbreviations)
- Artist database maintained in Trello, exported to `Data/artists.json`

## Development Notes

### Test Organization
The project uses a three-tier testing approach:
- **pytest tests** (`Tests/`): Formal test suite with 49 tests (`test_main_ytdlp.py`, `test_security_measures.py`)
  - Configuration: `pytest.ini` in project root with `testpaths = Tests`
  - Run with: `pytest Tests/`
- **E2E tests** (`Tests/`): Interactive end-to-end testing (`e2e_main.py`, `e2e_config.py`)
  - Files renamed without `test_` prefix to prevent pytest collection
  - Documentation in `Tests/README-E2E-TESTS.md` and `Docs/E2E-TESTING-GUIDE.md`
- **Standalone scripts** (`Tests-Standalone/`): Utility scripts and one-off tests
  - Contains ~40 standalone test/utility scripts
  - Includes test fixtures and data files

### CHANGELOG Rule

Every commit that modifies project files (excluding docs-only changes) must have a corresponding changelog entry. The changelog is split into four files by audience — record the entry in the one that matches what changed:
- **`CHANGELOG.md`** — the main scripts (`main-yt-dlp.py`, `main-ertflix-series.py`, and their ERTFlix capture helpers).
- **`CHANGELOG-Utils.md`** — the remaining standalone utilities (`Utils/main-suggest-boost.py`, `Utils/main-get-artists-from-trello.py`, and the URL-extraction helper in `Tests/`). The extracted audio/dedupe/qBittorrent utilities are tracked in `av-utils/CHANGELOG.md`.
- **`CHANGELOG-Project.md`** — project-wide tooling/dependency changes (linters, type checkers, `pip-audit`/CVE bumps, the shared virtual environment, security review).
- **`webapp/CHANGELOG.md`** — the web app (`webapp-yt-dlp.py` + the `webapp/` package). Bump `webapp/__init__.py`'s `VERSION` (independent of `main-yt-dlp.py`) for webapp code changes.

Conventions (same across all four files):
- Use the actual commit timestamp: `git log -1 --format=%cd --date=format:'%Y-%m-%d-%H%M'`
- Record under `### Added`, `### Changed`, or `### Fixed` as appropriate
- Can be included in the same commit or a follow-up commit

### General Notes
- Documentation is minimal - mainly workflow guides in `Docs/`
- Beta features and experiments are in `Beta/` directory
  - When making global changes, skip all files in the Beta/ directory
- The project expects Windows-style executable paths but runs on WSL/Linux, so both should be supported
- any python packages that you install should be added to requirements.txt file. make sure file is in git

- parse date strings with 'arrow' package
- pluralize counted nouns with the `inflect` package — never the manual `"(s)"` idiom. Use the shared helpers in `common_av.text`: `count_noun(count, noun)` → `'0 videos'`/`'1 video'`/`'2 videos'`, `plural_noun(noun, count)` for the bare word (when an adjective sits between the count and the noun, e.g. `N leftover files`), and `plural_verb(verb, count)` (pass the singular third-person form, e.g. `'has'`, `'remains'`) so a count-governed verb agrees too
- quoted strings should use single quotes instead of double except for these cases:
  - the string to be displayed contains single quotes
  - use double quotes for docstrings
  - if there is an embedded single quote in a string, do not escape it with a backslash. instead, use double quotes around the whole string
- in the logger_config, move local functions (name start with _) before any global function. do the same whenever adding local functions

## Code Quality and Type Checking

The project uses multiple linting and type checking tools to maintain code quality:

### Type Checking with mypy
- **Status**: Full mypy compliance (0 errors)
- **Type stubs installed**: `types-requests`, `types-yt-dlp`
- **Path handling**: All path/directory operations use `pathlib.Path` instead of `os` module
- **Function signatures**: Use `Path | str` for parameters that accept both types
- **Type hints**: All functions have proper type annotations
- **Modern union syntax**: Use `X | None` instead of `Optional[X]`, use `X | Y` instead of `Union[X, Y]`
- **Parameterized generics**: Use `dict[str, Any]` not bare `dict`, `list[str]` not bare `list`

### Linting Tools
- **ruff**: Style + unused imports
- **mypy**: Static type checking
- **ty**: Fast type checker (Astral; stricter than mypy)
- **bandit**: Security scanning
- **pip-audit**: Dependency CVE scanner. Blocks only on actionable findings — FAIL when a CVE has a Stable, installable fix; WARN (`pip-audit (Warning)`, exit 0) when CVEs exist but every fix is too new / missing / pinned; PASS when clean (logic in `common_linters.pip_audit`)
- **deptry**: Unused/missing/misplaced dependency detection
- **pylint**: Code quality metrics, unused variable detection. Also lints every hyphenated entry-point script, top level and `Utils/` (`_PYLINT_ENTRY_POINTS` in `run-linters.py`, passed as explicit file paths since `pylint .` skips hyphenated files during directory traversal — add a new hyphenated script there, or pylint never sees it); `[tool.pylint.basic] module-naming-style = "any"` suppresses only the module-name `C0103`
- **pydoclint**: Docstring linting
- **vulture**: Dead code detection
- **pyupgrade**: Syntax modernisation (modifies files in place)
- **eslint** / **jshint**: JavaScript linting (`JS-files/`)

### Path Handling Convention
- **Use `pathlib.Path`** for all file/directory operations
- **Avoid `os.path`** functions (join, abspath, exists, etc.)
- Use `Path.resolve()` instead of `os.path.abspath()`
- Use `Path.mkdir()` instead of `os.makedirs()`
- Use `Path / 'file'` instead of `os.path.join()`
- **Exception**: `os.getenv()` is acceptable for environment variables (not a path operation)

### Blank Line Rules (PEP 8)
- **2 blank lines** before and after top-level function and class definitions
- **2 blank lines** after the last top-level function/class (before `if __name__`)
- **1 blank line** between methods inside a class
- **Maximum 2** consecutive blank lines allowed

### Code Organization
- No unused imports or variables
- Functions accept `Path | str` for flexibility
- Convert to Path early, work with Path throughout

### Lazy Imports (PEP 810)
Slow third-party imports are deferred with a module-level `__lazy_modules__` list, placed after the
module docstring and before the imports:

```python
# PEP 810: lazy on Python 3.15+, ignored (eager) on older versions; <why it can wait>.
__lazy_modules__ = ['yt_dlp']

import yt_dlp
```

- **Why the list, not `lazy import`**: the `lazy` keyword is a `SyntaxError` on 3.12 (the Linux venv);
  3.15 (the Windows venv) honours the list, 3.12 ignores it and imports eagerly. Switch to `lazy import`
  only once every venv is 3.15+ and `requires-python` is raised.
- **List the full dotted name being imported**: `from rich.console import Console` needs `'rich.console'`,
  not `'rich'`.
- **A module-level use cancels it**: any use of the name at import time (a call, a base class, a
  decorator, a class-body expression) loads the module immediately. Move such uses into a function, e.g.
  `common_av.text` creates the inflect engine in a `functools.cache` getter instead of at module level.
  Names used only in annotations are fine (3.14+ does not evaluate annotations at import).
- **Errors move**: a missing package fails at first use, not at import. Keep optional-dependency
  `try: import x except ImportError` blocks eager, or the fallback never triggers.
- Applied in `funcs_video_info/metadata.py` (`yt_dlp`), `funcs_ertflix_automation/*` and
  `main-ertflix-series.py` (`playwright.sync_api`, `questionary`, `rich`), and in `common_av`
  (`inflect`, `requests`, `smtplib`). Check with `python -X importtime ./main-yt-dlp.py --help` on 3.15.

### Subprocess Output Encoding
- Any `subprocess.run` / `subprocess.Popen` / `subprocess.check_output` call that **captures output in text mode** (`capture_output=True`, `stdout=PIPE`, or `stderr=PIPE`, together with `text=True`) MUST pass `encoding='utf-8', errors='replace'`.
- **Why**: on Windows, text mode defaults to the cp1252 codec. External tools (yt-dlp, ffmpeg/ffprobe, git) emit UTF-8 — file paths, tags, commit messages — often with non-Latin-1 characters (Greek, Hebrew, CJK). cp1252 can't decode them, so the stdout/stderr reader thread crashes silently and `result.stdout` / `result.stderr` come back `None`, causing a confusing downstream error (e.g. `expected string or bytes-like object, got 'NoneType'`).
- Byte-mode captures (no `text=True`) return `bytes` and are unaffected; uncaptured calls have no buffer to decode and need nothing.

## Environment Variables

The tool supports several environment variables for configuration:

### LINTER_GATE
Controls the linter-freshness gate that runs at the start of `main()`.

- **Default**: gate enabled. `main-yt-dlp.py` calls `gate_on_linter_freshness()` (from the shared `common_linters.watch_state`) right after parsing arguments.
- **Behaviour**: `pip-audit` and `freshness` drift without any code change (new CVEs, new releases), and `freshness` now includes pip-audit, so the gate tracks one timestamp. When `freshness` ran in the last 24 hours, the gate prints when it ran and `no linter run needed`. Otherwise it prompts `Run freshness (updates + CVEs) now? [Y]es, then continue / [n]o, continue / [q]uit`: Enter/`y` runs `run-linters.py --tool freshness --batch`, which refreshes the state, and continues when it passes — on a failure (a CVE with a Stable, installable fix, or a pip-audit error) it asks `Continue anyway? [y/N]`, defaulting to exit; `n` continues without running it; `q` exits with code 1. `--batch` skips the upgrade-script offer, so after a failure run the generated `pip-upgrade-stable-<os>` script yourself. The prompt shows even in PyCharm's Run window (where `isatty()` is False); a genuinely headless stdin continues without blocking.
- **Set `LINTER_GATE=off`** to skip the gate entirely.
- **Refresh the state** it reads with `./run-linters.py --tool freshness`, which records both the `freshness` and `pip_audit` entries. State lives in `av-utils/Data/linter-watch-state-<os>.json`.

### YTDLP_RETRIES
Controls the number of download retries for handling YouTube throttling and connection drops.

- **Default**: 100 retries
- **Valid values**: Positive integers (1, 2, 3, ... 100, 500, etc.)
- **Location**: Set before running the script
- **Purpose**: YouTube often throttles or drops connections during large downloads. The retry mechanism allows yt-dlp to keep attempting until successful.

**Usage:**
```bash
# Linux/WSL/macOS
export YTDLP_RETRIES=50
./main-yt-dlp.py --only-audio "URL"

# Windows PowerShell
$env:YTDLP_RETRIES="50"
./main-yt-dlp.py --only-audio "URL"
```

**Implementation:** `_get_download_retries()` in `funcs_for_main_yt_dlp/_download_common.py` validates the value and raises `ValueError` if not a positive integer.

### NOTIFICATIONS
Controls whether Slack and/or Gmail notifications are sent.

- **Valid values**: empty/`N`/`NO` (none), `S` (Slack), `G` (Gmail), `ALL` (both) - case-insensitive
- **Default**: Disabled (opt-in model) if not set
- **Purpose**: Granular control over notification channels

**Usage:**
```bash
# No notifications (default)
./main-yt-dlp.py --only-audio "URL"

# Slack only
export NOTIFICATIONS=S
./main-yt-dlp.py --only-audio "URL"

# Gmail only
export NOTIFICATIONS=G
./main-yt-dlp.py --only-audio "URL"

# Both Slack and Gmail
export NOTIFICATIONS=ALL
./main-yt-dlp.py --only-audio "URL"
```

**Implementation:** Checked in `main()` before building notifiers list. Invalid values log warning and disable notifications.

**Breaking changes (as of 2026-02-16):**
- Removed legacy `Y`/`YES` support → use `ALL` instead
- Default changed from enabled to disabled (opt-in model)

### NOTIF_MSG
Adds custom suffix to notification titles for environment identification.

- **Purpose**: Distinguish notifications from different environments (e.g., "PROD", "TEST", "DEV")
- **Format**: Appended to notification titles with dash separator
- **Applied to**: Slack message title, Gmail subject line, Gmail HTML body `<h3>` tag
- **Empty/whitespace handling**: Treated as "not set" (no suffix added)

**Usage:**
```bash
export NOTIFICATIONS=ALL
export NOTIF_MSG="PROD"
./main-yt-dlp.py --only-audio "URL"
# Slack: "🚀 Download STARTED - PROD"
# Gmail subject: "🚀 yt-dlp Download STARTED - PROD"
```

**Implementation:** Read in `main()` and passed to all `send_all_notifications()` calls.

### FFMPEG_OPTS
Optional ffmpeg audio-filter string injected into the `ExtractAudio` postprocessor during audio extraction. Mirrors the `FFMPEG_OPTS` convention in the sister `losslesscut-csv` project.

- **Format**: body of an ffmpeg `-af` filter chain (e.g. `'volume=2.0'`, `'loudnorm=I=-16:TP=-1.5:LRA=11'`)
- **Applied to**: audio extraction only (mp3 / m4a / flac). Video downloads are untouched.
- **Scope**: passed to yt-dlp as `--postprocessor-args ExtractAudio+ffmpeg:-af <value>` — confined to the audio-extraction PP so it does not break the `EmbedThumbnail` / `Metadata` / `FixupM4a` postprocessors (all of which use `-c copy` and would crash on `-af`).

**Usage:**
```bash
# Linux/WSL/macOS — double amplitude
FFMPEG_OPTS='volume=2.0' ./main-yt-dlp.py --only-audio --audio-format m4a "URL"

# EBU R128 normalisation
FFMPEG_OPTS='loudnorm=I=-16:TP=-1.5:LRA=11' ./main-yt-dlp.py --only-audio "URL"
```

**Implementation:** read in `extract_single_format()` (`funcs_for_main_yt_dlp/download_audio.py`); empty/unset is the normal case and is a no-op.

### YTDLP_USE_COOKIES
Enables downloading age-restricted or private videos using browser cookies.

- **Valid values**: `chrome`, `firefox`, `none` (no cookies, Facebook default included); any other value falls back to `firefox` with a warning
- **Unset**: `cookie_browser(url)` (`funcs_utils/yt_dlp_utils.py`) gives **Facebook URLs on native Windows** Firefox cookies (`DEFAULT_FACEBOOK_COOKIE_BROWSER`) — Facebook shows some videos only to a logged-in session. Everything else stays anonymous: other sites (cookies add `--sleep-requests 1` and risk the YouTube account), and WSL/Linux/macOS (the Windows Firefox profile is unreachable; yt-dlp fails with `could not find firefox cookies database`). `get_cookie_args(url=…)` and `warn_if_auth_error(…, url=…)` take the URL for this; without one there is no default
- **Purpose**: Use logged-in browser session to access restricted content
- **Auto-includes**: `--no-cache-dir` and `--sleep-requests 1` flags for reliability
- **Cookie-less retry**: the flat probes (`is_playlist()`, `get_playlist_entries()`) run through `_extract_flat_with_cookie_retry()` (`funcs_video_info/metadata.py`), which retries once without the cookies when the cookie-bearing attempt fails — YouTube answers a session it considers stale with `The page needs to be reloaded.`. Mirrors `get_video_info()`, whose `_attempt()` drops the cookies after the first try. Format errors are re-raised without a retry; with no cookies configured only the single cookie-less attempt runs.
- **Facebook 'Cannot parse data'**: `retry_on_facebook_parse_error()` gives every Facebook probe/download `FACEBOOK_PARSE_ATTEMPTS` (4) tries, cookies on the first only — Facebook serves an unparseable page variant at random. A video visible only to logged-in users fails all four (logged-out Facebook returns a generic page with no video data): the helper logs a login-cookies hint naming the cookies used, then raises `FacebookLoginRequiredError` (a `RuntimeError`), which `main()` reports as one `Download failed:` line with **no traceback** and exit code 1 (non-zero, so `Utils/main-fetch-mail-urls.py` does not label the mail `yt-done`).
- **Failure hint**: when a download fails with an auth-style error, `warn_if_auth_error()` (`funcs_utils/yt_dlp_utils.py`) logs a warning that the cause may be cookies — none configured, or the configured cookies are missing/expired/wrong-browser. Detected via `is_auth_error()` (sign-in / private / members-only / age-restricted / HTTP 403 patterns). The previous per-call `INFO` "Using cookies from … browser" line is now `DEBUG`.

**Usage:**
```bash
# Linux/WSL/macOS
export YTDLP_USE_COOKIES=firefox
./main-yt-dlp.py --only-audio "URL"

# Windows PowerShell
$env:YTDLP_USE_COOKIES="chrome"
./main-yt-dlp.py --only-audio "URL"
```

## Notifications (Slack and Gmail)

The tool can send notifications via Slack and/or Gmail for download start/success/failure/cancellation events.

### Setup
Create a file `git_excluded.py` in the project root (not tracked by git):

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
- Enable 2-Step Verification first: https://myaccount.google.com/security
- Generate App Password: https://myaccount.google.com/apppasswords
- Select app: "Mail", device: "Other (custom name)"
- Copy the 16-character password exactly as shown

**Note:** You can configure one, both, or neither notification method. Each runs independently.

### Features
- **Multiple notifiers**: Slack and Gmail notifications run independently — one failure doesn't block the other
- **Session tracking**: Each run generates a unique session ID `[YYYY-MM-DD HH:mm hostname]` that appears in both start and end messages for easy correlation
- **Security**: Credentials are never logged, even with `--verbose` flag
  - urllib3 and requests loggers are suppressed by default
  - Use `--show-urls` flag only for debugging (exposes webhook URL in logs)

### Message Content
- **Start message**: URL, selected parameters (with-audio, only-audio, title, artist, album)
- **Success/failure/cancellation message**: All parameters, file counts, elapsed time
- **Slack format**: Markdown with `*bold*` and bullet points
- **Gmail format**: HTML email with subject line indicating status

### File Counting
The script accurately tracks only files created during the current run:
- Counts existing files in output directories before download starts
- Counts final files after download completes
- Reports the difference (newly created files only)
- Works correctly even if output directories contain files from previous runs
- Applies to video files (yt-videos/), audio files (yt-audio/, yt-audio-mp3/, yt-audio-flac/)

### Architecture
Notifications use a strategy pattern in the shared `common_av.notifications` package (promoted from this repo to `common-av-codebase`):
- `base.py` - NotificationHandler abstract base class
- `slack_notifier.py` - SlackNotifier implementation
- `gmail_notifier.py` - GmailNotifier implementation
- `message_builder.py` - Shared message formatting
- `__init__.py` - Exports + `send_all_notifications()` helper

`main-yt-dlp.py` imports these via `from common_av.notifications import ...`.

### Troubleshooting Gmail
If you get "Authentication failed" errors:
```bash
# Run diagnostic tool
./Tests-Standalone/test_gmail_auth.py
```
This will test your Gmail configuration and show specific error messages.

## Linting

The project uses `run-linters.py` (project root) to run all linting tools. Each tool can be run individually or all in parallel via Claude sub-agents.

### Available Tools

| Tool | Purpose |
|------|---------|
| `ruff` | Style + unused imports (replaces flake8 + isort) |
| `mypy` | Static type checking |
| `ty` | Fast type checker (Astral; stricter than mypy) |
| `bandit` | Security scanning |
| `pip-audit` | Dependency CVE scanning |
| `deptry` | Unused/missing/misplaced dependency detection |
| `pydoclint` | Docstring linting |
| `pylint` | Code quality |
| `vulture` | Dead code detection |
| `radon` | Cyclomatic complexity (informational only) |
| `freshness` | Outdated packages with release age + New/Stable badge; includes pip-audit (CVE column); generates the platform upgrade script (opt-in; fails only on a CVE with a Stable, installable fix) |
| `pyupgrade` | Syntax modernisation (modifies files in place) |
| `eslint` | JavaScript linting (`JS-files/`) |
| `jshint` | JavaScript linting (`JS-files/`) |

### Running One or More Tools
```bash
source ../.venv-av-linux/bin/activate && ./run-linters.py --tool ruff
./run-linters.py --tool ruff mypy pylint   # several tools; rich PASS/FAIL summary at the end
```

`--tool` accepts one or more names. Each runs, its pass/fail is cached, and a `rich` columnar
summary of every invoked tool is printed at the end (the run-all path prints it too). Exit code
is `0` only if all passed, else `1`.

### List All Tools
```bash
./run-linters.py --list
```

### Running All Linters (Claude Sub-Agent Workflow)

When asked to "run linters" or "lint the code", Claude should:
1. Call `./run-linters.py --list` to get tool names
2. Spawn **one `general-purpose` sub-agent per tool in parallel** (single message, multiple Agent tool calls)
3. Each sub-agent runs: `source ../.venv-av-linux/bin/activate && ./run-linters.py --tool <name>`
4. Report pass/fail summary after all sub-agents complete

### Notes
- `radon` always exits 0 (complexity is informational)
- `freshness` is opt-in via `--tool freshness` and needs network. `freshness` also runs pip-audit: the table gains a **CVE** column (vulnerable packages with no fix get their own row), and the status follows the pip-audit rules — **FAIL** when a CVE has a Stable, installable fix or pip-audit errored, **WARN** when CVEs exist but none has such a fix, otherwise informational. Each advisory contributes its lowest Stable, unheld fix newer than the installed version, and a package's target is the highest of those. When the latest release is not safe, the upgrade script gets an exact `python -m pip install <pkg>==<target>` line. A run whose audit errored does not update the watch state, so the gate asks again. Venv-scoped, so output is identical from any sibling; pre-releases and intentional caps (e.g. `skylos <4.12`) are excluded, mirroring what `pip-compile --upgrade` can move. Renders a `rich` table (Package / Current / Latest / Age (days) / Action) where **Age** is days since the latest release was published on PyPI with a red **`New`** (`< 8` days) / green **`Stable`** (`≥ 8` days) badge, and **Action** flags sdist-only releases as `⚠ build from source`. It then writes `pip-upgrade-stable-<os>.sh` (e.g. `pip-upgrade-stable-linux.sh`) **or** `pip-upgrade-stable-windows.ps1` (gitignored) containing only the Stable packages — only the script for the OS it is running on, since the per-OS venvs differ and a cross-OS script installs packages against constraints that never applied there; the generated header records platform and Python version. It then interactively offers to display/run it (non-interactive callers skip the prompts). Implemented by `run_freshness()` in the shared `common_linters/freshness.py`
- `pyupgrade` detects modifications via file hashes (not `git diff`); exit code 1 means files were changed (review + commit required)
- `eslint` and `jshint` are skipped automatically when no JS files are found
- A tool that did not run is shown `SKIPPED` in the summary (not `PASS`) and does not fail the run. `skylos` (opt-in here) is skipped on Python 3.15+, where it is not installed — its `tree-sitter` dependency has no cp315 wheel, so `pyproject.toml` requires skylos only below 3.15. The Windows venv is 3.15, so `--tool skylos` works only on Linux/WSL (3.12)
- `EXCLUDED_DIRS` is defined in `project_defs.py` — edit there to change which directories are excluded from linting (most tools)
- `bandit` exclusions and skips are configured in `[tool.bandit]` in `pyproject.toml`
- `deptry` exclusions are configured in `[tool.deptry]` in `pyproject.toml`
- `ty` exclude list is hardcoded in `_build_cmd()` in `run-linters.py` (mirrors bandit exclude pattern)
- Running with no arguments runs all tools sequentially (radon excluded)
- `flake8` and `isort` were removed — replaced by `ruff`
- The tool list comes from the shared `common_linters.linters_defs.LINTER_TOOLS` (single source of truth across the sibling projects). `run-linters.py` filters it locally via `_FULLY_EXCLUDED={'deadcode'}` / `_DEFAULT_SKIP={'skylos'}`; the canonical (blocking) subset for the hook is `common_linters.linters_defs.CANONICAL_LINTER_TOOLS`

### Git Pre-Commit Hook

A tracked git hook lints staged Python/JS/TS changes with the canonical linters before each commit (eslint and jshint run only when the commit stages a JS/TS file). Enable it once per clone (`.git` is shared between WSL and Windows, so one install covers both):

```bash
./Utils/install-git-hooks.py              # enable  (sets core.hooksPath=git-hooks)
./Utils/install-git-hooks.py --uninstall  # disable (unsets core.hooksPath)
```

- `git-hooks/pre-commit` — POSIX `sh` shim selecting the shared per-OS venv; prepends its bin to `PATH` (hooks run without the venv activated).
- `git-hooks/pre_commit_lint.py` — runs `CANONICAL_LINTER_TOOLS` (ruff, mypy, bandit, pydoclint, pylint, vulture, pyupgrade) via `run-linters.py`, plus `JS_LINTER_TOOLS` (eslint, jshint) when a staged file has a JS/TS suffix (`JS_TS_SUFFIXES`, case-insensitive; files in `EXCLUDED_DIRS` such as `JS-files-diag/` do not count); **skips** commits that touch only docs or only a `VERSION = ...` line; exits 1 (blocks) on any failure. Bypass with `git commit --no-verify`.
- The hook is **not active until installed** — `core.hooksPath` is a per-clone setting.