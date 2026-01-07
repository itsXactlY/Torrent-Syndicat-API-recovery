# Usage Guide

## CLI Script

### Step 1: Install deps

```bash
pip install -r requirements.txt
```

### Step 2: Get your API credentials

1. Visit your tracker's API documentation
2. Note the API base URL from the "servers" section
3. Generate or copy your API key from account settings

### Step 3: Run recovery

```bash
python torrent-recovery.py /bla/torrents \
  --api-url "https://YOUR_TRACKER/api_HASH/v1" \
  --api-key YOUR_API_KEY \
  --auto-download
```

### Output

Script creates:
- **torrent_urls.json** - JSON file with all found torrents
- **.torrent files** - If `--auto-download` is on

### Example Output

```
📁 Scanning: /bla/torrents
📊 42 unique names found

[1/42] Searching: "Ubuntu 22.04 LTS"
  ✓ Found: Ubuntu 22.04 LTS x86_64
  📦 3.5 GB | 👥 1240 Seeders
  ⬇️  Download: https://tracker/download/12345...
  ✓ Saved: Ubuntu 22.04 LTS.torrent

...

✅ Recovery done: 38/42 successful
```

## Web-UI

1. Open `index.html` in browser
2. Type in your API URL and Key from the tracker docs
3. Add extra names for manual testing
4. Click "Start Recovery"
5. Download urls or .torrent files directly

## Tips

- **Rate Limiting**: Script pauses 500ms between requests
- **Parallel Requests**: Use `--concurrent 5` for 5 simultanous requests
- **URLs Only**: Without `--auto-download` only urls saved to json
- **Custom API**: Change `--api-url`, `--browse-endpoint`, and `--download-endpoint` as needed
