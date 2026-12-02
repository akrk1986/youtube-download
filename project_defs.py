"""Project-wide constants and configuration values for the YouTube downloader application."""

# ---------------------------------------------------------------------------
# Linting: three-tier file classification
# ---------------------------------------------------------------------------

# Category 1 — Primary code (full linting by all tools):
#   funcs_*, main-*.py, run-linters.py, project_defs.py, Tests/, Tests-Standalone/, JS-files/
# Category 2 — Scratch files (light or no linting): none currently
# Category 3 — Non-code (excluded from all tools):
EXCLUDED_DIRS: list[str] = [
    # Non-code / third-party
    'Beta', 'node_modules',
    # Output / runtime
    'yt-videos', 'yt-audio', 'yt-chapters', 'Logs',
    # Tool caches and IDE
    '.git', '.idea', '.mypy_cache', '.pytest_cache', '__pycache__',
    '.ruff_cache', '.skylos', '.pyscn',
    # Project-specific runtime / config (not source)
    '.claude', '.ertflix-profile',
    # Obsolete / diagnostic
    'JS-files-diag',
]

# Audio processing constants
DEFAULT_AUDIO_QUALITY: str = '192k'
DEFAULT_AUDIO_FORMAT: str = 'm4a'
VALID_AUDIO_FORMATS: set[str] = {'mp3', 'm4a', 'flac'}

# YouTube URL validation
MAX_URL_RETRIES: int = 3

# Supported domains
VALID_YOUTUBE_DOMAINS: tuple[str, ...] = ('youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be')
VALID_FACEBOOK_DOMAINS: tuple[str, ...] = ('facebook.com', 'www.facebook.com', 'fbcdn.net', 'fb.com', 'fb.me')
VALID_OTHER_DOMAINS: tuple[str, ...] = ('www.ertflix.gr', 'ertflix.gr', 'api.ertflix.opentv.com')

VALID_DOMAINS_ALL: tuple[str, ...] = VALID_YOUTUBE_DOMAINS + VALID_FACEBOOK_DOMAINS + VALID_OTHER_DOMAINS

# Domains whose URLs should be probed for playlists / chapters.
# Add a domain here to enable that capability check for it.
PLAYLIST_CAPABLE_DOMAINS: tuple[str, ...] = VALID_YOUTUBE_DOMAINS
CHAPTER_CAPABLE_DOMAINS: tuple[str, ...] = VALID_YOUTUBE_DOMAINS

# Output directories
VIDEO_OUTPUT_DIR: str = 'yt-videos'
AUDIO_OUTPUT_DIR_M4A: str = 'yt-audio'        # M4A is the default format -> primary audio dir
AUDIO_OUTPUT_DIR_MP3: str = 'yt-audio-mp3'    # For MP3 files
AUDIO_OUTPUT_DIR_FLAC: str = 'yt-audio-flac'  # For FLAC files

# Subprocess timeout constants (in seconds)
SUBPROCESS_TIMEOUT_YOUTUBE: int = 300  # 5 minutes for YouTube yt-dlp operations
SUBPROCESS_TIMEOUT_FACEBOOK: int = 300
SUBPROCESS_TIMEOUT_OTHER_SITES: int = 5400  # 1.5 hours for other sites (some are very slow)

# Regex patterns
# Remove leading non-alphanumeric characters (supports English, French, Turkish, Greek, Hebrew)
# Includes: Latin-1 Supplement (\u00c0-\u00ff) and Latin Extended-A (\u0100-\u017f) for French/Turkish
LEADING_NONALNUM_PATTERN: str = r'^[^a-zA-Z0-9\u00c0-\u00ff\u0100-\u017f\u0370-\u03FF\u05d0-\u05ea]+'
MULTIPLE_SPACES_PATTERN: str = r'\s+'
# Facebook prefixes video titles with engagement counts, e.g.:
#   '17K views · 376 reactions | <real title> | <page>'
#   '15K reactions · 3.2K shares | <real title>'
#   '31 reactions | <real title>'
# Matches one or more '<count> <counter><separators>' groups at the start of the title, in any
# order, and consumes the trailing separators too, leaving the real title. Counts are 376, 17K,
# 1.4K, 2.3M or 1,234. The counter must be in the closed list ENGAGEMENT_COUNTER_TYPES (singular
# forms; the plural 's' is optional) — extend it when Facebook shows a new one. A count followed by
# any other word ('3 Likes and a Song') is not a prefix. Trade-off: a genuine title that opens with a
# listed counter ('3 Views of Mount Fuji') loses it.
# Case-insensitivity is inline (?i) rather than re.IGNORECASE because this same string is handed
# to yt-dlp's --replace-in-metadata as an argv element, where flags cannot be passed.
ENGAGEMENT_COUNTER_TYPES: tuple[str, ...] = ('view', 'reaction', 'share')
ENGAGEMENT_SEPARATORS_PATTERN: str = r'[\s\u00b7\u2022,|:\-\u2013\u2014]'
ENGAGEMENT_COUNTER_PATTERN: str = (r'\d[\d,.]*\s*[KMB]?\s+(?:' + '|'.join(ENGAGEMENT_COUNTER_TYPES) + r')s?\b'
                                   + ENGAGEMENT_SEPARATORS_PATTERN + r'*')
ENGAGEMENT_PREFIX_PATTERN: str = r'(?i)^\s*(?:' + ENGAGEMENT_COUNTER_PATTERN + r')+'
# File names (extension included) are cut to MAX_FILENAME_LENGTH characters. A download's base name
# gets MAX_OUTPUT_STEM_LENGTH, leaving room for the longest final extension ('.flac'), so the
# post-download sanitize pass never cuts it again -- a second cut would drop a disambiguating
# video-id suffix and desync the name from the collision check.
MAX_FILENAME_LENGTH: int = 64
MAX_OUTPUT_STEM_LENGTH: int = MAX_FILENAME_LENGTH - len('.flac')
# Audio Title tags are cut to this length after artist detection has read the full title.
MAX_TITLE_TAG_LENGTH: int = 64
CHAPTER_TIMESTAMP_PATTERNS: tuple[str, ...] = (
    r'(\d{1,2}:\d{2}(?::\d{2})?)\s*[-–—]\s*(.+?)(?=\n|$)',  # 12:34 - Chapter Name
    r'(\d{1,2}:\d{2}(?::\d{2})?)\s+(.+?)(?=\n|$)',  # 12:34 Chapter Name
    r'(\d{1,2}:\d{2}(?::\d{2})?)\s*[:\-–—]\s*(.+?)(?=\n|$)',  # 12:34: Chapter Name
)
# Title-first numbered tracklist: 'NN. Title  START[ - END]' (leading number optional,
# title before the first timestamp = start). Used with re.MULTILINE for --list-chapters manual.
# Inter-token whitespace is horizontal-only ([^\S\n]) so a match never spans line breaks.
NUMBERED_TRACKLIST_PATTERN: str = r'^[^\S\n]*(?:\d+\.[^\S\n]*)?(.+?)[^\S\n]+(\d{1,2}:\d{2}(?::\d{2})?)\b'
SAFE_FILENAME_PATTERN: str = r'[^\w\s-]'
WHITESPACE_TO_UNDERSCORE_PATTERN: str = r'[-\s]+'

# File glob patterns
GLOB_MP3_FILES: str = '*.mp3'
GLOB_M4A_FILES: str = '*.m4a'
GLOB_FLAC_FILES: str = '*.flac'
GLOB_MP4_FILES: str = '*.mp4'

# yt-dlp command-line flags
YT_DLP_IS_PLAYLIST_FLAG: str = '--yes-playlist'
