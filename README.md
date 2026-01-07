# 🧲 Torrent Recovery Tool

Complete toolkit for scanning a local directory and recovering .torrent files via torrent tracker API.

## Features

- ✅ **Auto Directory Scanning** - Scans folder and extracts filenames
- ✅ **Async API Search** - Parallel requests for fast processing
- ✅ **Auto-Download** - Optionally download .torrent files auto
- ✅ **Detailed Logging** - Step-by-step progress tracking
- ✅ **Rate Limiting** - 500ms delay between requests
- ✅ **Error Handling** - Robust error processing and reporting

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### CLI (Recommended)

```bash
# Basic usage - replace URL and KEY with your tracker's values
python torrent-recovery.py /home/user/Downloads \
  --api-url "https://YOUR_TRACKER/api_HASH/v1" \
  --api-key YOUR_API_KEY

# With auto-download
python torrent-recovery.py /home/user/Downloads \
  --api-url "https://YOUR_TRACKER/api_HASH/v1" \
  --api-key YOUR_API_KEY \
  --auto-download

# With custom output directory
python torrent-recovery.py /home/user/Downloads \
  --api-url "https://YOUR_TRACKER/api_HASH/v1" \
  --api-key YOUR_API_KEY \
  --output-dir ./recovered \
  --auto-download

# With more parallel requests
python torrent-recovery.py /home/user/Downloads \
  --api-url "https://YOUR_TRACKER/api_HASH/v1" \
  --api-key YOUR_API_KEY \
  --concurrent 5 \
  --auto-download
```

## Output

- `torrent_urls.json` - All found torrents with links
- `.torrent` files (if `--auto-download` is enabled)

## API Configuration

**IMPORTANT:** You MUST get the API URL and your API key from your tracker's official documentation.

Check `CONFIG.md` for more details on API endpoints and parameters.
