# API Configuration

**IMPORTANT:** All API configuration values MUST come from your tracker's official API documentation. Never hardcode these values.

## Getting Your API Credentials

1. Check your tracker's official API documentation (usually at `/api` or `/apidoc`)
2. Look for the "servers" section to find the base URL
3. Generate or retrieve your API key from your account settings

## Basic Setup

```bash
python torrent-recovery.py /bla/torrents \
  --api-url "https://YOUR_TRACKER_DOMAIN/api_HASH/v1" \
  --api-key YOUR_API_KEY \
  --browse-endpoint /browse.php \
  --download-endpoint https://YOUR_TRACKER_DOMAIN/download.php
```

## Common Parameters

If your tracker uses different endpoints:

- `--api-url` - Full base URL including /v1 or similar version path
- `--browse-endpoint` - Search endpoint (e.g., `/search`, `/browse.php`, `/torrents`)
- `--download-endpoint` - Download endpoint URL

Example for alternative API:
```bash
python torrent-recovery.py /bla/torrents \
  --api-url "https://api.example.com/v1" \
  --api-key YOUR_KEY \
  --browse-endpoint /search?query= \
  --download-endpoint https://api.example.com/download
```

## Response Parsing

Script tries to parse standard API responses:
- Array Response: `[{...}, {...}]`
- Object with `results`: `{results: [{...}]}`
- Object with `data`: `{data: [{...}]}`

Keys it extracts:
- `name` or `title` - Torrent Name
- `id` - Torrent ID for download
- `size` - Torrent Size in bytes
- `seeders` - Seeders count
