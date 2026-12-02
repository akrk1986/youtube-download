# Changelog — Main Scripts

All notable changes to the main scripts (`main-yt-dlp.py`, `main-ertflix-series.py`, and their ERTFlix capture helpers) are documented in this file. Utility-script history is in [CHANGELOG-Utils.md](CHANGELOG-Utils.md); project-wide tooling/dependency history is in [CHANGELOG-Project.md](CHANGELOG-Project.md); the web-app history is in [webapp/CHANGELOG.md](webapp/CHANGELOG.md).

## [2026-12-02-1645] - main scripts: style-review fixes

### Fixed
- **`--rerun` works from any folder.** `Data/last_url.txt` is now found next to `main-yt-dlp.py`, as
  `Data/artists.json` already was. Before, it was relative to the current folder, so a run started
  elsewhere read and wrote a different file.
- `Data/last_url.txt` is read and written as UTF-8 (Windows defaulted to cp1252).

### Changed
- **One URL prompt.** The interactive prompt in `main-yt-dlp.py` (hard-coded 3 tries) and the one in
  `validate_and_get_url` are replaced by a shared `prompt_for_url()` (`funcs_for_main_yt_dlp/url_validation.py`)
  that uses `MAX_URL_RETRIES` and pluralizes "attempts remaining" with `count_noun`.
- `main()` parses `--audio-format` with the same validating parser as the download step, instead of
  splitting the string a second time.
- `main-ertflix-series.py`: the `S<NN>E<NN>` code is built by one helper; a failure to mute the player
  is logged at DEBUG instead of being swallowed; the embedded JS uses single quotes.
- Style cleanups in both scripts: imports moved out of functions, keyword arguments, docstring order,
  a redundant pylint disable removed. VERSION bumped to `2026-12-02-1645` in both scripts.

## [2026-11-24-1851] - ERTFlix capture script: token URL always first in the summary

### Fixed
- **`JS-files/capture-working-play-click.js`: the summary lists the token URL first.** It printed the
  first two captured URLs by position, then only video-related ones, so a request seen before the
  token request (e.g. the metadata calls made when switching season) became `#1` and the token URL
  could be missing from the summary and the saved `concise-summary-*.txt` altogether. The summary is
  now grouped by type — token URLs, then Shaka manifests, then other video URLs — and says so when
  no token URL was captured. ERTFlix's metadata API (`api.ertflix.opentv.com/metadata/`, whose
  paths contain `/vod/`) no longer counts as video-related. The console and file summaries share
  one builder. VERSION bumped to `2026-11-24-1851`.

## [2026-11-24-1837] - ERTFlix series browser: code-review fixes

### Fixed
- **Every episode number in a menu is unique**: episodes matched to the ERTFlix data claim their
  official numbers first; an episode whose number is already taken gets the next free number above
  the highest (with a warning). Before, a duplicate number made one episode unselectable by number.
- **An episode numbered 0 can be selected**: `0` picks it and Quit becomes `q. Quit`; otherwise
  `q/0` quits as before.
- **Typing a number with no item keeps the highlight**: `1`,`0` in a 9-item menu no longer falls
  back to `0` (Quit).
- **Episode matching uses the season's official number** (`Season.official_number`), not the
  displayed one, when only some seasons are found in the data.
- **A forwarded `--date=YYYY-MM-DD` is respected**; the broadcast date is no longer added on top.
- **A malformed API entry is skipped on its own**; the rest of the response is still read.

### Changed
- Private functions come before public ones in `episode_scraper.py`, `season_scraper.py` and
  `main-ertflix-series.py`; keyword arguments for typed calls.

## [2026-11-24-1810] - --date tag; ERTFlix broadcast date written to the file

### Added
- **`main-yt-dlp.py --date YYYY-MM-DD`** sets the date tag of the downloaded video/audio (validated
  with arrow; ignored for playlists). It is written through `--parse-metadata
  '<date>:(?P<meta_date>.+)'`, which `--embed-metadata` saves as the date tag; the full date is kept
  (VLC shows only the year).
- **`main-ertflix-series.py` passes the episode's broadcast date** as `--date` when it is known
  (a `--date` given by the user wins), so the file carries the original broadcast date.

### Changed
- **`main-ertflix-series.py` waits for Enter after the download** too (`Download finished, press
  Enter to exit` / `Download failed (exit code N), …`), so the terminal window stays open.

## [2026-11-24-1713] - ERTFlix series browser: official episode numbers and broadcast dates

### Added
- **Official season/episode numbers and broadcast dates** from the JSON the ERTFlix page loads
  (`funcs_ertflix_automation/api_metadata.py`): the season list, each season's newest episodes, and
  the full episode list of a clicked season. Episodes are matched by id, then by title, and take
  the official number and the broadcast date (Greek time); unmatched ones keep the page-based
  number. This fixes To Alati tis Gis season 11 (`In Crete…` is S11E01, not S11E06) and keeps the
  gaps ERTFlix has (season 11: episodes 1–5 and 8).
- **Date column** in the episode table, and the table title says the list's order: `Newest first`,
  `Oldest first`, or `Episode dates unknown, order same as on the site`.
- **Episode order per program** in the program list (Parea newest first, To Alati tis Gis oldest
  first), used for episodes missing from the ERTFlix data.
- **`Selected SxxEyy: <title>`** is logged after an episode is picked.
- **Dry-run waits for Enter** (`Dry-run mode, press Enter to exit`) so the terminal window does
  not close.

### Fixed
- **Episodes with the same title both appear** (Parea's two `Holiday Special` episodes): the page
  scrape tells cards apart by their id.
- **Long episode menus fit the terminal**: the list scrolls inside a menu capped at the terminal
  height, Up/Down stop at the ends instead of wrapping, and PgUp/PgDn/Home/End move further.

## [2026-11-24-1627] - ERTFlix series browser: arrow keys and numbers in every menu

### Fixed
- **Season and episode menus take arrow keys again**: inside the Playwright session an asyncio loop
  runs in the main thread, so questionary failed (`asyncio.run() cannot be called from a running
  event loop`) and fell back to the numbered prompt. The menu now runs in a worker thread.
- **The episode menu works at all as an arrow-key menu**: its type-to-filter clashed with
  questionary's j/k keys, so it always fell back. Type-to-filter is removed.

### Added
- **Typed numbers in the arrow-key menus**: typing `12` highlights item 12, `q`/`0` Quit and `s`
  Back to seasons; Enter selects. The numbered prompt stays as the fallback for consoles that can't
  show the menu (PyCharm Run window).

## [2026-11-24-1626] - ERTFlix series browser: program menu, season/episode numbering

### Added
- **Program menu**: `main-ertflix-series.py` run without a URL first asks which program to open —
  Parea, To Alati tis Gis (Το Αλάτι της Γης) or Nykhta Stasou — then continues with seasons and
  episodes as before. `--program <name>` with a known name skips the menu; a URL still works as
  before. The picked program's name goes into `--title` and `NOTIF_MSG` (`To Alati tis Gis S10E02`).
  The list lives in `funcs_ertflix_automation/programs.py`.
- **New program: To Alati tis Gis (Το Αλάτι της Γης)** —
  `https://www.ertflix.gr/#/details/ERT_DS018967_E0`. Its episodes are listed oldest first on the
  page. `--program "To Alati tis Gis"` opens it directly.
- **`--log-api`** saves every JSON response the ERTFlix page receives to
  `Logs/ertflix-api-<timestamp>.jsonl` (debug aid; used to find the episode metadata).

### Fixed
- **A forwarded flag value is no longer taken as the URL**: with the URL optional, `mp3` in
  `--audio-format mp3` was parsed as the series URL. The URL is now the first `http(s)://` argument.
- **Seasons no longer appear twice**: labels are normalized (`Season Season 10` → `Season 10`)
  before de-duplication.
- **Season numbers**: a number in the label is the season number (`Season 11` → 11); year labels
  (`Season 2026 - 2027`) are numbered by rank, oldest = 1, so Parea shows 3/2/1.
- **Episode numbers on pages that list oldest first**: rising `Episode N` titles mark the list as
  oldest first, and the top card becomes episode 1.

## [2026-11-02-1537] - sanitize_string: no punctuation left at the cut

### Fixed
- **A file name cut to fit the 64-character limit no longer ends in punctuation**: `sanitize_string`
  (`funcs_utils/string_sanitization.py`) now strips `.`, `,`, `;`, `-`, `_` and opening brackets at the
  cut, not just spaces. A cut ending on `.` gave `Title..mp4`, and without an extension a trailing dot
  that Windows drops silently, so the name on disk differed from the recorded rename.

### Changed
- **The allowed-character filter is one precompiled regex** (`_DISALLOWED_CHARS`) instead of a call per
  character, with the Greek/Hebrew/Latin-1 ranges written as `\u` escapes. Kept characters are unchanged.

## [2026-11-02-1134] - sanitize_string: split into helpers

### Changed
- **`sanitize_string` (`funcs_utils/string_sanitization.py`) is split into helpers** (radon complexity
  D 22 → B 9): `_split_extension` (supported extension + subtitle language tag) and `_is_allowed_char`
  (the kept alphabets); the extension list and allowed-character sets are module constants. File names
  are unchanged — checked against the previous version on about 590,000 inputs.

## [2026-11-02-1101] - main-yt-dlp: split _execute_main into helpers

### Changed
- **`_execute_main` is split into smaller helpers** (radon complexity D 25 → C 14): `_check_playlist`
  (playlist detection and video count), `_prepare_output_dirs` (output folders and leftover cleanup)
  and `_detect_chapters_or_exit` (chapter detection; `--list-chapters` aborts when there are none).
  Behaviour is unchanged.

## [2026-10-27-1838] - faster startup on Python 3.15 (lazy imports)

### Changed
- **Heavy imports load on first use on Python 3.15+** (PEP 810, through a module-level
  `__lazy_modules__` list; Python 3.12 ignores it and imports them eagerly as before). `yt_dlp` in
  `funcs_video_info/metadata.py`, and `playwright.sync_api` / `questionary` / `rich` in
  `main-ertflix-series.py` and `funcs_ertflix_automation/`. On Windows 3.15, `main-yt-dlp.py` loads in
  0.21 s instead of 2.24 s (with the matching `common_av` 1.3.1 change), and `main-ertflix-series.py`
  in 0.17 s instead of about 0.5 s; `--help`, argument errors and a run stopped at the linter gate
  benefit most. Downloads load each module when they first need it.
- CLAUDE.md documents the pattern ("Lazy Imports (PEP 810)").

## [2026-10-18-1557] - Facebook: login-cookies hint, clean exit, Firefox cookies by default on Windows

### Added
- **Login-cookies hint for Facebook.** When every 'Cannot parse data' attempt on a Facebook URL
  fails, the video is most likely shown only to logged-in users (logged-out Facebook returns a
  generic page with no video data). A warning now says so and names the cookies that were used, or
  how to turn them on.
- **Firefox cookies by default for Facebook on native Windows.** With `YTDLP_USE_COOKIES` unset, the
  new `cookie_browser(url)` gives Facebook URLs Firefox cookies on native Windows. Other sites stay
  anonymous, and so do WSL/Linux/macOS, where the Windows Firefox profile can't be read.
- **`YTDLP_USE_COOKIES=none`** turns cookies off explicitly, Facebook default included.

### Changed
- `get_cookie_args()` and `warn_if_auth_error()` take the URL, and the auth hint names the cookies
  actually used. The playlist probe now honours `none` (it used to treat it as Firefox).

### Fixed
- **No traceback when a Facebook video can't be read.** The new `FacebookLoginRequiredError` is
  reported as one `Download failed:` line, exit code 1.
- **`--version` reported an older stamp.** `main-yt-dlp.py` had two `VERSION` lines, and the stale
  second one won.

## [2026-10-13-1355] - fix: cut the title tag after artist detection, for audio and video alike

### Fixed
- **Greek-artist detection again sees the whole title.** The previous release cut the Title tag to 64
  characters inside yt-dlp, before `set_artists_in_audio_files()` searched it for known artists, so an
  artist credited late in a long title was missed. The yt-dlp cut rule (`TITLE_TRUNCATE_PATTERN`) is
  gone; the tag is now cut to `MAX_TITLE_TAG_LENGTH` (64) right after detection.
- **A video and its audio carry the same title.** The new `cut_title_tags_in_videos()` applies the same
  cut (`_cut_long_title()`) to the MP4 files in `yt-videos/`, so the `.mp4` and `.m4a`/`.mp3` Title tags
  match. Like the audio step, it covers every file in the folder, not only the new download.
- **The collision suffix always survives.** A suffix longer than the 59-character budget no longer
  overflows it, and the video id is sanitized before it is appended, so the post-download rename pass
  cannot rewrite it.

## [2026-10-13-1327] - fix: cut long titles to one length budget; keep the collision suffix

### Fixed
- **Long titles (common on Facebook) no longer reach the Title tag in full.** After the
  engagement-prefix strip, a second `--replace-in-metadata` rule (`TITLE_TRUNCATE_PATTERN`) cuts the
  title to 64 characters (`MAX_FILENAME_LENGTH`).
- **The "name already taken" check now matches what lands on disk.** The download cut the base name
  to 64, then the post-download sanitize pass cut the whole name (extension included) to 64, so the
  base name shrank to 60. The check looked for the 64-character name and missed existing files, and a
  disambiguating ` <video id>` / `-N` suffix was cut straight back off. Download base names are now
  capped at `MAX_OUTPUT_STEM_LENGTH` (64 minus `.flac`), with the title part shortened so the suffix
  stays whole, so the post-download pass leaves them untouched. Files downloaded earlier with a
  60-character base name are not recognised by the check.

## [2026-09-16-1808] - fix: strip any run of Facebook views/reactions/shares counters

### Fixed
- **Facebook titles like `15K reactions · 3.2K shares | …` and `31 reactions | …` are now cleaned.**
  The engagement-prefix rule required exactly `<count> views … <count> reactions …`, so these titles
  kept their counters in the file name and title tag. `ENGAGEMENT_PREFIX_PATTERN` (`project_defs.py`)
  now matches one or more `<count> <counter><separators>` groups in any order, where the counter is in
  the new closed list `ENGAGEMENT_COUNTER_TYPES` (`view`, `reaction`, `share`, singular or plural). A
  count followed by any other word is left alone. A genuine title starting with a listed counter
  (`3 Views of Mount Fuji`) now loses it — an accepted trade-off.

## [2026-09-16-1742] - fix: keep subtitle extensions when sanitizing names; remove --json

### Fixed
- **Subtitle files no longer lose their extension after download.** `sanitize_string()`
  (`funcs_utils/string_sanitization.py`) only recognised media extensions, so `--subs` output such as
  `<title>.el.srt` was treated as extensionless and truncated to 64 characters, leaving a bare
  `…Rebetiko Vol.5` file in `yt-videos/`. `srt`, `vtt` and `ass` are now recognised, the language tag
  (`el`, `en-US`, …) is kept, and the stem is truncated against the final extension only, so the
  subtitle keeps the same stem as its `.mp4` and players still pair them.

### Removed
- **The `--json` option** (yt-dlp `--write-info-json`) and the `YT_DLP_WRITE_JSON_FLAG` constant. No
  code read the written `.info.json`; chapter handling gets its metadata in memory via
  `get_video_info()`. `run_yt_dlp()` drops its `write_json` parameter.

## [2026-09-12-1851] - fix: type the flat-probe result with a cast instead of a mypy-only ignore

### Fixed
- **`ty` no longer fails on `_extract_flat()`** (`funcs_video_info/metadata.py`). The yt-dlp stubs
  type `extract_info()`'s result as the `_InfoDict` TypedDict, which is not assignable to the
  function's `dict[str, Any] | None` return type. The line carried `# type: ignore[return-value]`,
  a mypy error code that `ty` does not honour. It now returns `cast('dict[str, Any]', …)`, which
  satisfies both checkers without a suppression. No behaviour change.

## [2026-09-08-1529] - fix: strip Facebook's "N views M reactions" title prefix

### Fixed
- **Facebook downloads no longer carry the engagement prefix in the file name or the title tag.**
  Facebook reports a music video's title as `17K views · 376 reactions | <real title> | <page>`, so
  files landed as `17K views 376 reactions Vasiliki Stefanou ….m4a` and `--embed-metadata` wrote the
  same string into the TITLE tag. The counters identify nothing, and because `sanitize_string()`
  truncates the whole file name to 64 characters they cost ~25 characters of real title — one
  sample was cut to `… Μαριάννα Παπαμακαρίου Marianna Papa.m4a`, losing the rest of the artist name
  and the song entirely. `ENGAGEMENT_PREFIX_PATTERN` (`project_defs.py`) now matches
  `<count> views<separators><count> reactions<separators>` — counts as `376`, `17K`, `1.4K`, `2.3M`
  or `1,234` — and `_strip_engagement_prefix()` (`funcs_for_main_yt_dlp/_download_common.py`)
  removes it in `_build_output_template()` before the name is sanitized and before the generic-title
  check, so `17K views · 3 reactions | Video` still falls back to `<uploader> <upload date>`. The
  same pattern is handed to yt-dlp as `--replace-in-metadata title <pattern> ''` (skipped when
  `--title` is given, whose `.+` rule already overwrites the field), which cleans the embedded tag
  and — being a `pre_process` rule — also cleans a playlist's `%(title)s` name.

  Both counters are required, in that order: a genuine title such as `3 Views of Mount Fuji`, a
  views-only prefix, or counters that are not leading are all left untouched. A comment or share
  count would survive, since the pattern stops after `reactions`.

## [2026-08-26-1941] - fix: retry the flat metadata probes without browser cookies

### Fixed
- **`funcs_video_info/metadata.py`** (`VERSION` → `2026-08-26-1941`): with `YTDLP_USE_COOKIES` set,
  YouTube can reject the cookie-bearing probe with `The page needs to be reloaded.` — its response
  to a session it considers stale, which a live browser rotating the cookies yt-dlp copied produces
  routinely. `is_playlist()` logged that at ERROR (harmless, but alarming, since it returns False
  and the run continues as a single video) and `get_playlist_entries()` raised `RuntimeError`,
  killing a playlist run outright. Both now go through `_extract_flat_with_cookie_retry()`, which
  retries once without the cookies — the retry `get_video_info()` has always done, where
  `_attempt()` drops them after the first try. The failed cookie attempt drops to DEBUG; the ERROR
  is logged only when the cookie-less attempt fails too. A format error is re-raised without a
  retry (it is not a session problem), and no attempt is wasted when no cookies are configured.
  Verified live against a real cookie failure: a 200-entry playlist enumerated through a rejection
  that used to be fatal. Four tests in `Tests/test_playlist_entries.py`.

## [2026-08-23-1136] - fix: retry Facebook 'Cannot parse data' regardless of browser cookies

### Fixed
- **`funcs_utils/yt_dlp_utils.py` + `__init__.py`, `funcs_video_info/metadata.py`,
  `funcs_for_main_yt_dlp/_download_common.py`, `main-yt-dlp.py`** (`VERSION` → `2026-08-23-1136`):
  audio downloads of Facebook URLs failed with `ERROR: [facebook] …: Cannot parse data` even though
  the video download of the same URL had just succeeded. The retry added in `2026-07-11-0025`
  diagnosed this failure as cookie-induced and so ran it only when `YTDLP_USE_COOKIES` was set —
  but measuring the same URL over 10 identical probes with **no cookies at all** failed 3 times out
  of 10. Facebook serves the unparseable page variant at random, independently of the browser
  cookies; the earlier "retry without cookies" worked because it was a *second attempt*, not
  because it dropped the cookies. With no cookies configured there was no retry at all, so a
  transient error became a hard failure — and an `--only-audio` run rolls the dice three times
  (the probe in `extract_audio_with_ytdlp()`, the probe in `_build_output_template()`, and the
  download itself) against roughly two for a video-only run, which is why audio failed far more
  often. New `retry_on_facebook_parse_error()` retries any such failure up to
  `FACEBOOK_PARSE_ATTEMPTS` (4) times, `FACEBOOK_PARSE_RETRY_DELAY` (2 s) apart, no longer gated on
  cookies; both `get_video_info()` and `_run_yt_dlp_subprocess()` route through it, and each still
  drops `--cookies-from-browser` after the first attempt (harmless, and the anonymous page is the
  simpler variant). Every other error propagates immediately and unchanged.
- `TestFacebookCookieFallback` in `Tests/test_main_ytdlp.py` asserted the now-disproven
  "no cookies → no retry" rule; it now asserts the retry happens without cookies configured, plus a
  new case covering recovery on a later attempt. An autouse fixture stubs the between-attempt sleep.

## [2026-08-15-1100] - fix: unique output file names + correct artist tag

### Fixed
- **`funcs_for_main_yt_dlp/_download_common.py`, `main-yt-dlp.py`** (`VERSION` → `2026-08-15-1100`):
  Facebook reports the title `Video` for many of its URL forms, so every Facebook download was named
  `Video.<ext>` and landed on the same file. yt-dlp does not overwrite an existing target — it logs
  `has already been downloaded`, keeps the old media, and still runs the Metadata + EmbedThumbnail
  postprocessors — so each new download left a file whose audio/video came from the *previous* clip
  while its tags and cover art came from the new one. `_build_output_template()` now replaces titles
  that identify no particular video (`GENERIC_VIDEO_TITLES`) with `<uploader> <upload date>`, and
  `_unique_output_stem()` appends the video id (or a `-2`/`-3` suffix, for sources reporting no id)
  when the base name is already taken in the output folder. Playlists keep yt-dlp's own template.
- **`funcs_for_main_yt_dlp/download_audio.py`**: the artist tag was embedded as the literal `NA` for
  any video whose `artist` field is absent. The directive `'artist:%(uploader)s'` had its halves
  reversed — `--parse-metadata FROM:TO` reads FROM and stores it into TO, so it meant "read artist,
  write it into uploader"; with no artist field the FROM template renders as `NA`, which overwrote
  `uploader` and was then picked up by yt-dlp's artist→uploader fallback chain. All three artist
  directives now use the codebase's existing FROM-template/TO-regex idiom
  (`'%(artist)s:(?P<meta_artist>.+)'`, `'%(uploader)s:(?P<meta_artist>.+)'`). Videos that credit
  neither an artist nor an uploader now get `N/A` (`UNKNOWN_ARTIST`) instead of `NA`, marking the
  file for manual tagging. Album Artist is still forced empty for the dupe-staging workflow.
- Covered by 16 new tests in `Tests/test_main_ytdlp.py` (`TestOutputFileNaming`,
  `TestUnknownArtistFallback`).

## [2026-07-11-0025] - fix: retry Facebook downloads without browser cookies on 'Cannot parse data'

### Fixed
- **`funcs_utils/yt_dlp_utils.py` + `__init__.py`, `funcs_video_info/metadata.py`,
  `funcs_for_main_yt_dlp/_download_common.py`, `main-yt-dlp.py`** (`VERSION` → `2026-07-11-0025`):
  Facebook group-post share links failed with yt-dlp's `ERROR: [facebook] …: Cannot parse data` when
  `YTDLP_USE_COOKIES` was set — logged-in Facebook serves the group-post page variant, which yt-dlp
  versions newer than 2026.6.9 (incl. latest 2026.7.4) cannot parse, while the same URL works
  anonymously. New `is_facebook_parse_error()` detects this failure; the metadata probe
  (`get_video_info`) and the video/audio download runner (`_run_yt_dlp_subprocess`) now retry once
  without `--cookies-from-browser` (with a warning) before giving up. Other errors propagate
  unchanged. Covered by 8 new tests in `Tests/test_main_ytdlp.py` (`TestFacebookCookieFallback`).

## [2026-07-07-1427] - fix: --artist no longer overwritten by artist detection

### Fixed
- **`funcs_audio_processing/unified.py` + `__init__.py`, `funcs_for_main_yt_dlp/audio_processing.py` +
  `download_audio.py`, `main-yt-dlp.py`** (`VERSION` → `2026-07-07-1427`): a user-specified
  `--artist` was silently replaced whenever the video title contained a known artist from
  `Data/artists.json` — the post-download artist detection overwrote the tag unconditionally. With
  Greek music the title nearly always names the artist/channel, so `--artist` appeared to be ignored
  in favour of the uploader. `custom_artist` is now threaded through `process_audio_tags` →
  `set_artists_for_format` → `set_artists_in_audio_files`, which skips artist detection when it is
  set (the date-format fix, track-number clearing, and original-filename tagging still run). The
  value itself is embedded during download via the ffmpeg postprocessor-args, as before — that part
  already won over yt-dlp's uploader mapping.
- The yt-dlp command no longer derives artist from the video
  (`--parse-metadata 'artist:%(artist|uploader)s'`) when `--artist` is given
  (`extract_audio_with_ytdlp`), and logs that the custom artist takes precedence.
- Misleading log fixed: files updated without an artist change now log
  `(metadata fixes, artist unchanged)` instead of `artist set to ''`.

## [2026-07-06-1017] - grammatically-correct pluralization of counted nouns

### Changed
- **`main-yt-dlp.py`** (`VERSION` → `2026-07-06-1017`) and its helpers now pluralize counted nouns
  with the `inflect`-backed helpers in `common_av.text` (`count_noun` / `plural_noun` / `plural_verb`)
  instead of the manual `"(s)"` idiom, so messages read `1 video` / `2 videos` / `0 videos` (acronyms
  as `URLs`) and count-governed verbs agree.

## [2026-06-30-1549] - fix: apply custom --artist/--album to the M4A, not just the MP4

### Fixed
- **`funcs_for_main_yt_dlp/_download_common.py`, `download_audio.py`** (`VERSION` → `2026-06-30-1549`): custom `--artist` / `--album` now reach the extracted **M4A** file, not only the MP4. yt-dlp keeps only the last `--postprocessor-args` for a given postprocessor key; the M4A path emitted a separate `ffmpeg:-movflags +faststart`, which silently replaced the `ffmpeg:-metadata artist=… album=…` entry that `_append_common_flags` adds (the MP4 path has no faststart arg, so it was unaffected). `_append_common_flags` now accepts `extra_ffmpeg_args` and merges the M4A faststart into the single shared `ffmpeg:` postprocessor-args entry. Added `Tests/test_download_metadata_args.py` (4 regression tests).

## [2026-06-30-1332] - abort early (with a warning) on an empty playlist

### Added
- **`funcs_video_info/metadata.py`**: `EmptyPlaylistError` (subclass of `RuntimeError`) — `get_playlist_entries()` now raises it for the no-entries case instead of a plain `RuntimeError`, so callers can tell an empty playlist apart from a genuine enumeration failure. Exported from `funcs_video_info`.

### Changed
- **`main-yt-dlp.py`** (`VERSION` → `2026-06-30-1332`): an empty playlist now aborts as early as possible — right after playlist detection, before the start notification, output-dir creation, chapter detection, and any yt-dlp run. `main()` catches `EmptyPlaylistError`, logs `Playlist is empty — nothing to download.` at **warning** level (an empty playlist is a normal outcome, not an error), and exits `0`. Previously the empty case was swallowed at `debug` level and the script fell through to a no-op download. Genuine enumeration failures still fall through to the quiet `debug` log.
- **Tests**: `Tests/test_playlist_entries.py` (4 tests) covers the empty → `EmptyPlaylistError` signal, the RuntimeError-subclass guarantee, the populated-playlist result, and that extraction failures stay a plain `RuntimeError`.

> Web-app changes that previously lived here (`2026-06-30-1319`, `2026-06-30-1408`) moved to [webapp/CHANGELOG.md](webapp/CHANGELOG.md).

## [2026-06-30-1044] - print playlist size at download start

### Added
- **`main-yt-dlp.py`** (`VERSION` → `2026-06-30-1044`): when the URL is a playlist, the script now enumerates its size up front (via `get_playlist_entries`) and logs `Playlist contains N video(s)`. Playlist detection was moved ahead of the start notification so the count is also passed as `playlist_count` into the `start` `NotificationData` — the Slack/Gmail start message now reports the playlist size. Single-video URLs are unaffected; enumeration failures fall back to a `debug` log. Relies on `NotificationData.playlist_count` added in `common-av-codebase` (`2026-06-30-1041`).

## [2026-06-30-1015] - warn on auth-style download failures; quiet cookie INFO log

### Added
- **`funcs_utils/yt_dlp_utils.py`**: `is_auth_error()` detects authentication/cookie-style failures (sign-in required, private/members-only video, age restriction, HTTP 403) and `warn_if_auth_error()` logs a hint when a download fails for such a reason — either that no browser cookies are configured (set `YTDLP_USE_COOKIES=firefox`/`chrome`) or that the configured cookies are missing/expired/for the wrong browser. Both are exported from `funcs_utils`.
- Wired into the non-format error paths of `funcs_for_main_yt_dlp/download_video.py` (per-format and all-formats-exhausted) and `funcs_for_main_yt_dlp/download_audio.py`.

### Changed
- **`funcs_utils/yt_dlp_utils.py`** (`VERSION` → `2026-06-30-1015`): demoted the per-call `Using cookies from <browser> browser (YTDLP_USE_COOKIES=…)` message from `INFO` to `DEBUG` — `get_cookie_args()` is called several times per run, so it printed repeatedly. It is still visible with `--verbose`.
- **Docs**: README and CLAUDE.md cookie sections note the new auth-failure hint.

## [2026-06-25-1306] - gate the download on linter freshness

### Added
- **`main-yt-dlp.py`** (`VERSION` → `2026-06-25-1306`): `main()` now calls `gate_on_linter_freshness()` (from the shared `common_linters.watch_state`) right after parsing arguments. `pip-audit` and `freshness` are the two linters whose results drift without any code change (new CVEs, new releases); if neither has run in the last 24 hours the script prints what is stale and prompts `Exit now and run the linters? [Y/n]` (Enter/`y` aborts with `exit 1`, `n` continues). The prompt shows even in PyCharm's Run window (where `isatty()` is False). Bypass with `LINTER_GATE=off`; a genuinely headless stdin continues without blocking, so the qB-launched path never hangs. Refresh the state it reads with `python run-linters.py --tool pip-audit freshness` (or let the `av-utils` background watcher do it).

## [2026-06-16-0107] - Remove the --split-chapters option

### Removed
- **BREAKING — `--split-chapters` is gone** (`VERSION` → `2026-06-16-0107`). The chapter workflow is now `--list-chapters {json,manual}` (creates the segments CSV for the losslesscut-csv split), so the entire in-app split/remux/per-chapter-tag machinery was removed:
  - Deleted `funcs_for_main_yt_dlp/chapter_remux.py`, `funcs_audio_processing/common.py`, and `Tests-Standalone/test_chapter_regex.py`.
  - Removed `set_chapter_tags_for_format` + the `set_tags_in_chapter_*` aliases, `set_tags_in_chapter_audio_files`, `extract_chapter_info`, `sanitize_album_name`, `_build_filename_mapping`, `organize_media_files`, `check_output_dirs_empty`, and the `YT_DLP_SPLIT_CHAPTERS_FLAG` / `CHAPTER_FILENAME_PATTERN` / `MAX_ALBUM_NAME_LENGTH` constants.
  - Trimmed signatures: `DownloadOptions` (dropped `split_chapters`/`has_chapters`), `detect_chapters` (now a 3-tuple, also drops the unused `uploader_name`), `display_chapters_and_confirm` (display-only), `process_audio_tags`, and `organize_and_sanitize_files`.
- **Docs**: README and CLAUDE.md updated; the ERTFlix pass-through example and the standalone scripts de-reference the flag.

## [2026-06-15-1324] - CLI help: --version last; README sync

### Changed
- **`funcs_for_main_yt_dlp/utilities.py`** (`VERSION` → `2026-06-15-1324`): `--version` is now the last option before the mutually-exclusive audio group in `--help` (was listed before `--list-chapters`).
- **`README.md`**: synced the usage/help block with the current CLI — added the missing `--list-chapters {json,manual}` and `--show-urls` entries and reordered `--version` to last.

## [2026-06-15-1240] - Chapter CSV: --list-chapters json|manual, tracklist recovery, cleanups

### Changed
- **BREAKING — flag rename**: `--list-chapters-only` (boolean) → **`--list-chapters {json,manual}`**. `json` keeps the previous behavior (CSV from yt-dlp's native chapters); `manual` parses a title-first numbered tracklist from the description. `validate_list_chapters_only` → `validate_list_chapters` (`funcs_for_main_yt_dlp/utilities.py`, `__init__.py`); `main-yt-dlp.py` updated throughout.
- **`funcs_video_info/chapters.py`** (`VERSION` → `2026-06-15-1240`):
  - **Manual tracklist parser** (`_parse_numbered_tracklist`, `NUMBERED_TRACKLIST_PATTERN` in `project_defs.py`): recovers segments YouTube's auto-chapters drop when their start times overlap/precede the previous line (title-first `NN. Title  START - END` format). Emits every row as-is (no sort/dedup/overlap-filter); `manual` warns and falls back to native chapters when no tracklist is found. The chapter source is resolved once in `detect_chapters` so the count, on-screen display, and CSV are consistent.
  - **Song-title cleanup** (`_clean_song_title`): strips a leading `NN.`/`N.` track sequence and trailing periods (applied to the CSV song name and the split filename map).
  - **Duplicate handling**: identical CSV song names get a unique suffix (`name(01)`, `name(02)`, …) and every occurrence of any repeated name is marked **`SKIP`** in the comment column (e.g. recurring `Συνέντευξη` interview breaks), so the losslesscut-csv step skips them.
  - **Year column**: written only in the first CSV row; subsequent rows use `-`.

### Fixed
- **`main-yt-dlp.py`**: force UTF-8 stdout/stderr at startup (`_force_utf8_console`), fixing a `UnicodeEncodeError: 'charmap'` crash when printing Greek chapter titles on a cp1252 Windows console.

## [2026-06-14-1720] - Composer label matching: case/diacritics-insensitive + extendable

### Changed
- **`funcs_video_info/composer_extraction.py`** (`main-yt-dlp.py` `VERSION` → `2026-06-14-1720`): composer-credit matching is now case- and diacritics-insensitive and accepts all three orderings — `Μουσική`, `Μουσική/Στίχοι`, and `Στίχοι/Μουσική` (lyrics-only is ignored). The music/lyrics words come from extendable module-level lists (`MUSIC_LABELS` / `LYRICS_LABELS`) so synonyms can be added later. The description is scanned line by line and the first non-empty music credit wins; the captured name keeps its original spacing and diacritics.
- **`funcs_for_main_yt_dlp/download_audio.py`**: removed the `Video has uploader: ...` log line.
- **Tests**: `Tests/test_composer_extraction.py` extended for the reversed order, uppercase/accent-less labels, name-diacritics preservation, and lyrics-only being ignored.

## [2026-06-14-1658] - Set Composer tag from the Greek song description

### Added
- **`funcs_video_info/composer_extraction.py`** (new): `extract_composer_from_description()` parses a Greek video description for a `Μουσική:` or `Μουσική/Στίχοι:` (music / music & lyrics) credit and returns the composer name. Whitespace around the slash and colon is tolerated; the name keeps its internal spacing and is captured to the end of that line. Re-exported from `funcs_video_info`.
- **`funcs_for_main_yt_dlp/download_audio.py`** (`main-yt-dlp.py` `VERSION` → `2026-06-14-1658`): when extracting audio from a single video, the composer parsed from the (already-fetched) description is embedded as the **Composer** tag in mp3/m4a/flac via a yt-dlp `--parse-metadata` directive (sets `meta_composer`), and logged. `extract_single_format()` gained a `composer_pat` parameter. Skipped for playlists, consistent with `artist` handling.
- **Tests**: `Tests/test_composer_extraction.py` (10 tests for the parser) and `TestComposerEmbedding` in `Tests/test_main_ytdlp.py` (3 tests — directive injection + derivation from the description).

## [2026-06-05-1404] - Source shared tag handlers + notifications from common_av

### Changed
- **`main-yt-dlp.py`**: notifications are now imported from `common_av.notifications` instead of the in-repo `funcs_notifications` package (promoted to the shared `common-av-codebase`). Behaviour is unchanged.
- **`funcs_audio_processing/` (`__init__.py`, `unified.py`)**: audio tag handlers are now imported from `common_av.tag_handlers` instead of the in-repo `funcs_audio_tag_handlers` package (also promoted to `common-av-codebase`).
- **`funcs_utils/`**: `setup_logging` and `remove_diacritics` are re-exported from `common_av.log_config` / `common_av.text` (the bodies moved to `common-av-codebase`); the public `funcs_utils` names are unchanged so existing imports keep working. Removed `funcs_utils/logger_config.py`.

## [2026-06-02-1714] - UTF-8 decode for captured subprocess output

### Fixed
- **`funcs_for_main_yt_dlp/_download_common.py`, `funcs_for_main_yt_dlp/external_tools.py`, `funcs_video_info/chapters.py`, `funcs_video_info/metadata.py`** (plus `Tests/e2e_main.py`, `Tests-Standalone/setup-chromedriver-windows.py`, `Tests-Standalone/test_real_mp3_tags.py`): added `encoding='utf-8', errors='replace'` to every text-mode output-capturing `subprocess.run` call (yt-dlp download + `--version`, the ffprobe chapter-count / video-info probes, and test helpers). On Windows the default cp1252 codec crashes the stdout/stderr reader thread on non-Latin-1 bytes (e.g. Greek filenames) in yt-dlp/ffprobe output, leaving `stdout`/`stderr` as `None`. Mirrors the `common_av.boost` fix that surfaced this class of bug.

## [2026-06-01-1932] - Default audio format m4a; remap audio output dirs

### Changed
- **`main-yt-dlp.py`** (`VERSION` → `2026-06-01-1932`): the default `--audio-format` is now **m4a** (was mp3).
- **`project_defs.py`**: `DEFAULT_AUDIO_FORMAT` `'mp3'` → `'m4a'`. Replaced the generic `AUDIO_OUTPUT_DIR` constant with format-specific dirs: `AUDIO_OUTPUT_DIR_M4A='yt-audio'` (m4a is the default → primary dir), `AUDIO_OUTPUT_DIR_MP3='yt-audio-mp3'` (new), `AUDIO_OUTPUT_DIR_FLAC='yt-audio-flac'` (unchanged). `EXCLUDED_DIRS` and `.gitignore` add `yt-audio-mp3`.
- **`funcs_for_main_yt_dlp/file_organization.py`, `funcs_utils/file_operations.py`, `Utils/main-convert.py`**: use the format-specific output-dir constants.
- **Tests**: `conftest.py` fixtures and `test_main_ytdlp.py` assertions updated for the new default format and output dirs. Legacy `yt-audio-m4a/` on disk is left as-is (no migration).

## [2026-06-01-1206] - Skip playlist/chapter probes for non-YouTube URLs

### Changed
- **`main-yt-dlp.py`**: the playlist check (`is_playlist`) and chapter check (`detect_chapters`) — both YouTube-specific network probes — now run only for domains known to support those capabilities. Non-YouTube URLs (e.g. resolved ERTFlix CDN playback URLs, Facebook) skip the probes and are treated as not-a-playlist / no-chapters, avoiding wasted yt-dlp round-trips.
  - **`project_defs.py`**: added `PLAYLIST_CAPABLE_DOMAINS` / `CHAPTER_CAPABLE_DOMAINS` (both `= VALID_YOUTUBE_DOMAINS` today). A new domain is opted into either check by editing one tuple.
  - **`funcs_video_info/url_validation.py`**: added `are_playlists_supported()` / `are_chapters_supported()` (exported from `funcs_video_info`), used to gate the two checks.
- **Tests**: added capability-helper unit tests and a non-YouTube flow test asserting the probes are not called (40 tests pass).

## [2026-05-23-2218] - Stop filling Album Artist (reserve it for dupe staging)

### Changed
- The download/tagging pipeline no longer writes **Album Artist** (it had duplicated the Artist value). The Greek-singles duplicate-staging workflow uses Album Artist for its `DUPE-ORIGIN` marker, so the field is now left unset; **Artist is still set** everywhere it was.
  - **`funcs_audio_processing/unified.py`**: Greek-artist detection and the chapter-file uploader fallback set only the Artist tag.
  - **`funcs_for_main_yt_dlp/download_audio.py`**: dropped the yt-dlp `--parse-metadata album_artist:%(...)s` injection (and the now-unused `album_artist_pat` parameter of `extract_single_format`); still embeds `artist`.
  - **`funcs_for_main_yt_dlp/_download_common.py`**: `--artist` custom metadata no longer also writes `album_artist`.
- Affects new downloads only. Existing files keep their Album Artist until the dupe workflow processes them (staging overwrites it, restore clears it).

## [2026-05-15-1551] - Add FFMPEG_OPTS env var for audio-extraction filter

### Added
- **`funcs_for_main_yt_dlp/download_audio.py`**: `extract_single_format()` now reads `FFMPEG_OPTS` from the environment and passes it to yt-dlp as `--postprocessor-args ExtractAudio+ffmpeg:-af <opts>`. Lets the user boost (`volume=2.0`) or normalise (`loudnorm=I=-16:TP=-1.5:LRA=11`) extracted audio without a separate post-pass. Mirrors the FFMPEG_OPTS convention used in the sister `losslesscut-csv` project. Scoped to the `ExtractAudio` postprocessor only — a bare `ffmpeg:` prefix would also apply `-af` to `EmbedThumbnail` / `Metadata` / `FixupM4a` (all of which use `-c copy`) and crash the embed step, leaving an orphan `.webp` and a tag-less m4a.

## [2026-04-20-2238] - Refactor main-yt-dlp.py: move helpers into support modules

### Changed
- **`main-yt-dlp.py`** reduced from 747 to 413 lines by moving 9 helper functions into existing modules:
  - `funcs_for_main_yt_dlp/file_organization.py`: `cleanup_leftover_files`, `check_output_dirs_empty`, `count_initial_files`, `count_new_files`
  - `funcs_for_main_yt_dlp/utilities.py`: `parse_arguments`, `parse_and_validate_audio_formats`, `get_custom_metadata`, `validate_list_chapters_only`, `determine_audio_mode`
  - `funcs_video_info/chapters.py`: `detect_chapters` (formerly `_detect_chapters`)
- `__init__.py` exports updated for both packages.
- Test patches updated: `get_chapter_count` mock replaced with `detect_chapters` mock.
- Pylint score: 8.78 → 8.79.

## [2026-04-20-2205] - ERTFlix: refactor dom_scraper into focused modules + UX polish

### Changed
- **`funcs_ertflix_automation/dom_scraper.py`** (445 lines) split into three focused modules:
  - `season_scraper.py` — `Season` dataclass, `discover_seasons`, `select_season`, selectors.
  - `episode_scraper.py` — `Episode` dataclass, `discover_episodes`, `dump_debug_dom`, polling helper.
  - `player_scraper.py` — `click_episode_play`, `extract_player_info`, info-dialog selectors.
- `__init__.py`, `cli_prompts.py`, and `main-ertflix-series.py` updated to import from the new modules.
- `dom_scraper.py` removed.

## [2026-04-20-1257] - ERTFlix series browser: episode enrichment + UX improvements

### Added
- **Episode table** now shows four columns: `#`, `Duration`, `Title`, `Description` — `_BROWSER_SCRAPE_SCRIPT` traverses the sibling `.row` container to extract duration (`h4.clr-pri-text-f` first text node) and description (`p[aria-label]`). `Episode` dataclass gains `episode_id`, `duration`, `description` fields (default `''`).
- **Language change window**: after the page loads and before scraping begins, the script notifies the user that now is the time to switch the page language in the browser if desired, then waits for Enter.
- **Navigation in pickers**: `q`/`0` quits from either picker; `s` in the episode picker goes back to the season selector. `BackToSeasons` exception added to `errors.py`.

### Fixed
- Season selector no longer matches episode play buttons whose titles contain the word "season" — removed `button[aria-label*="season" i]` from `SEASON_BUTTON_SELECTORS` (season pickers are `<div>` elements, not `<button>`s); dropped the `button` prefix from the two Greek-word selectors for the same reason.

### Changed
- `main()` season+episode selection loop extracted into `_pick_season_and_episode()` helper to reduce local-variable and statement counts (pylint 9.08 → 9.26).

## [2026-04-19-2157] - Interactive ERTFlix series browser (`main-ertflix-series.py`)

### Added
- **`main-ertflix-series.py`**: new top-level CLI that drives Chromium (via Playwright) to an ERTFlix series URL, scrapes seasons + episodes, prompts the user via arrow-key menus (with a numbered `input()` fallback for consoles where `prompt_toolkit` can't drive the TTY), captures the token API URL when Play is clicked, and hands off to `main-yt-dlp.py --ertflix-program`. Unknown flags are forwarded verbatim to the downloader.
  - `--program <name>` — sets `--title "<program> S<NN>E<NN>"` on the hand-off and mirrors the same string into `NOTIF_MSG` for Slack/Gmail notifications (e.g. `Parea S02E08`). Greek program names work too.
  - Always sets `NOTIFICATIONS=ALL` in the subprocess environment so the download emits start/success/failure notifications.
  - `--headless`, `--debug-dom`, `--token-timeout`, `--dry-run`, `--verbose`, `--profile-dir`.
  - Persistent Chromium profile at `.ertflix-profile/` (gitignored) — log in once, cookies survive across runs. `ensure_authenticated()` detects `#/landing` / `#/login` redirects and pauses the script so the user can sign in inside the headed window.
  - Season + episode numbering mirrors the page's newest-to-oldest order: the newest season/episode receives the highest index, so `S02E26` refers to the 2nd season's 26th episode (oldest in that season).
  - Dry-run uses `shlex.join()` for shell-safe quoting — the printed hand-off command is copy-paste-runnable even when `--title` contains whitespace.
- **`funcs_ertflix_automation/`** package — `browser_session`, `season_scraper`, `episode_scraper`, `player_scraper`, `cli_prompts`, `handoff`, `errors`.
- **`Tests/test_ertflix_automation.py`** — 10 pytest tests (argv builder, season/episode pickers, token-URL fragment constant).
- **Dependencies**: `playwright`, `questionary`, `rich` added to `pyproject.toml` and `requirements.txt`. One-time install: `uv sync && python -m playwright install chromium`.
- **`.gitignore`**: `.ertflix-profile/` and `Logs/ertflix-debug-*.html`.

### Notes
- Episodes are identified by their Play-button `aria-label` (i.e. the title shown in the UI), not by a regex against image URLs — the DOM-based scrape is resilient to ID naming-scheme changes on the ERTFlix side.
- `discover_episodes` polls a single `page.evaluate(...)` snapshot until the set of hydrated titles is stable for several rounds, so all 25–30 cards are captured even when Angular renders them in bursts.
- The browser interceptor attaches a `page.on('request', ...)` listener (observational) rather than `page.route()` — blocking the request would prevent ERTFlix from generating a token URL with a valid `content_URL`.

## [2026-03-13-1803] - Fix ERTFlix mobile redirect when DevTools docked to side

### Fixed
- **`JS-files/capture-working-play-click.js`**: Added instruction to dock DevTools to the bottom (not the side). Docking to the side narrows the main window below ERTFlix's responsive breakpoint, causing it to show a mobile-app suggestion page instead of the episode list. Applies to both Chrome and Firefox. VERSION bumped to `2026-03-13-1803`.

## [2026-03-04-1303] - ERTFlix Tests Rewrite + Code Style Fixes

### Fixed
- **ERTFlix token handler tests**: rewrote `TestResolveErtflixTokenUrl` to match the current URL-parsing implementation (8 obsolete subprocess-mocking tests replaced with 4 accurate tests). The handler no longer calls yt-dlp as a subprocess — it extracts the playback URL directly from the `content_URL` query parameter.
  - File: `Tests/test_ertflix_token_handler.py`

### Changed
- **Code style fixes** across recently refactored modules:
  - `funcs_audio_processing/__init__.py`: replaced deprecated `from typing import Type` with built-in `type[]` (Python 3.9+)
  - `funcs_for_audio_utils/boost.py`: fixed function signature indentation to hanging-indent style
  - `funcs_for_audio_utils/conversion.py`: removed redundant type annotations from `Args:` docstrings; dropped unnecessary `_ = subprocess.run(...)` discards
  - `funcs_video_info/url_extraction.py`: widened `file_path` parameters to `Path | str`; replaced `open()` with `Path.read_text()`
- **CLAUDE.md**: updated test counts (101 total: 37 main, 19 security, 10 ertflix, 35 notifications)
- **Docs/CHANGELOG.md**: renamed to `Docs/CHANGELOG-old.md`

## [2026-02-28-1504] - Add --list-chapters-only Flag

### Added
- **`--list-chapters-only` flag**: lists chapters, creates segments CSV in `yt-chapters/`, downloads the video, then stops — skipping chapter remux, audio extraction, file organization, and audio tagging
  - Aborts with a clear error if the video has no chapters
  - Aborts with a clear error if a playlist URL is provided
  - Mutually exclusive with `--with-audio`, `--only-audio`, `--subs`, `--split-chapters`
  - Files: `main-yt-dlp.py`, `Tests/conftest.py`

## [2026-02-27-2128] - LosslessCut-csv Format + Output Dir Checks + yt-chapters/ Directory

### Changed
- **CSV format updated** to match LosslessCut-csv input format:
  - `album art timestamp` column added as column 2 (between `start time` and `end time`)
  - Each data row has an empty field for this column (LosslessCut-csv auto-selects)
  - `song name` field is sanitized to a valid filename (Linux + Windows), stripped of whitespace, and truncated to 60 characters
  - `artist name` and `album name` are mandatory in LosslessCut-csv: first row gets `Artist-name` / `Album-name` as placeholders; subsequent rows get `-`
  - File: `funcs_video_info/chapters.py`

### Added
- **Pre-flight directory check** for `--split-chapters` runs:
  - Aborts with a clear error if any output directory is non-empty before starting
  - Prevents mixing chapters from different videos in the same output directory
  - New helper `_check_output_dirs_empty()` in `main-yt-dlp.py`
- **Dedicated `yt-chapters/` output directory** for the segments CSV file:
  - CSV is now written to `yt-chapters/segments-hms-full.txt` instead of `yt-videos/`
  - The directory is created automatically when needed
  - `yt-chapters/` is excluded from git (added to `.gitignore`)
  - CSV is now created for both video and audio-only runs (`--only-audio --split-chapters` now also produces the CSV)

## [2026-02-18-1051] - Embed Thumbnail in Downloaded Videos

### Added
- **Embedded thumbnail in MP4 video downloads**: yt-dlp now embeds the YouTube thumbnail as cover art directly into the MP4 container
  - Windows Explorer displays the video thumbnail instead of the generic player icon
  - Implemented by adding `--embed-thumbnail` flag to `run_yt_dlp()` in `funcs_for_main_yt_dlp/download.py`
  - Chapter remuxing (`remux_video_chapters`) preserves the embedded thumbnail automatically via stream copy
  - Audio downloads (`extract_single_format`) already had `--embed-thumbnail` — no change needed there

## [2026-02-16-1738] - Enhanced Notification System

### Added
- **NOTIFICATIONS environment variable** now supports granular control:
  - `S` or `s` - Slack notifications only
  - `G` or `g` - Gmail notifications only
  - `ALL` or `all` - Both Slack and Gmail notifications
  - Empty / `N` / `NO` - No notifications (default)
- **NOTIF_MSG environment variable** for adding custom suffixes to notification titles
  - Helps distinguish notifications from different environments (e.g., "PROD", "TEST", "DEV")
  - Applied to Slack message title, Gmail subject line, and Gmail HTML body `<h3>` tag
  - Whitespace-only values are ignored

### Changed
- **BREAKING**: Default notification behavior changed from enabled to disabled (opt-in model)
- **BREAKING**: Removed legacy `Y`/`YES` values for NOTIFICATIONS - use `ALL` instead
- Invalid NOTIFICATIONS values now log warning and disable notifications (previously enabled them)

### Technical Details
- Modified 6 files in `funcs_notifications/` package to support `notif_msg_suffix` parameter
- Added `notif_msg_suffix` parameter to all notification functions and handlers
- Created comprehensive test suite: 35 new tests in `Tests/test_notifications.py`
- All tests passing, mypy clean, no new flake8 errors

### Migration Guide
Users need to update their environments:
- Change `NOTIFICATIONS=Y` or `NOTIFICATIONS=YES` → `NOTIFICATIONS=ALL`
- If relying on default enabled behavior, explicitly set `NOTIFICATIONS=ALL`

## [2026-02-15-1621] - Previous Version

(Earlier changes documented elsewhere)
