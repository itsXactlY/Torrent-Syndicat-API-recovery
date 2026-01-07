#!/usr/bin/env python3
"""
Torrent Recovery Tool - TS-API Edition
Scans a directory for filenames and downloads .torrent files via torrent-syndikat.org API
"""

import sys
import json
import asyncio # yey, pain and phun intended,.. bwah disgusting to touch this
import aiohttp
import argparse
from pathlib import Path
from typing import List, Dict, Set
import re


class TorrentRecoveryScanner:
    def __init__(self, source_dir: str, api_key: str, api_url: str, output_dir: str = None,
                 browse_endpoint: str = None, download_endpoint: str = None):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir or source_dir)
        self.api_key = api_key
        self.session = None
        self.results = {
            'found': [],
            'failed': [],
            'skipped': [],
            'total': 0
        }

        self.api_base = api_url
        self.browse_endpoint = browse_endpoint or '/browse.php'
        self.download_base = download_endpoint or 'https://torrent-syndikat.org/download.php'

    async def init_session(self):
        self.session = aiohttp.ClientSession(
            headers={'User-Agent': 'TorrentRecoveryTool/1.0'},
            timeout=aiohttp.ClientTimeout(total=30)
        )

    async def close_session(self):
        if self.session:
            await self.session.close()

    def scan_directory(self) -> Set[str]:
        names = set()

        if not self.source_dir.exists():
            print(f"❌ Directory not found: {self.source_dir}")
            return names

        print(f"📁 Scanning: {self.source_dir}")

        for item in self.source_dir.iterdir():
            clean_name = item.stem if item.is_file() else item.name

            if clean_name.startswith('.'):
                continue

            if clean_name.endswith('.torrent'):
                continue

            clean_name = re.sub(r'[_\-\.\[\]\(\)]+', ' ', clean_name).strip()

            if clean_name and len(clean_name) > 2:
                names.add(clean_name)

        return sorted(names)

    async def search_torrent(self, name: str) -> Dict:
        try:
            url = f"{self.api_base}{self.browse_endpoint}"

            params = {
                'apikey': self.api_key,
                'searchstring': name,
                'limit': 5,
                'offset': 0
            }

            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    return {'error': f'HTTP {response.status}', 'name': name}

                data = await response.json()

                rows = data.get('rows') or []

                if not rows:
                    return {'error': 'No results', 'name': name}

                torrent = rows[0]

                return {
                    'found': True,
                    'name': name,
                    'title': torrent.get('name', 'Unknown'),
                    'id': torrent.get('id'),
                    'size': torrent.get('size', 'Unknown'),
                    'seeders': torrent.get('seeders', 0),
                    'added': torrent.get('added'),
                }

        except asyncio.TimeoutError:
            return {'error': 'Timeout', 'name': name}
        except Exception as e:
            return {'error': str(e), 'name': name}

    async def download_torrent(self, torrent_id: int, name: str) -> bool:
        try:
            params = {
                'id': torrent_id,
                'apikey': self.api_key,
            }

            async with self.session.get(self.download_base, params=params) as response:
                if response.status != 200:
                    return False

                content = await response.read()

                if len(content) == 0:
                    return False

                safe_name = re.sub(r'[/<>:"|?*]', '', name).strip()
                if not safe_name:
                    safe_name = f'torrent_{torrent_id}'

                filepath = self.output_dir / f"{safe_name}.torrent"
                filepath.write_bytes(content)
                return True

        except Exception as e:
            print(f"  ❌ Download error: {e}")
            return False

    async def process_names(self, names: List[str], concurrent: int = 3):
        semaphore = asyncio.Semaphore(concurrent)

        async def limited_search(name, index):
            async with semaphore:
                progress = f"[{index + 1}/{len(names)}]"
                print(f"{progress} Searching: {name}")

                result = await self.search_torrent(name)
                await asyncio.sleep(0.5)
                return result

        tasks = [limited_search(name, i) for i, name in enumerate(names)]
        return await asyncio.gather(*tasks)

    async def recover(self, names: List[str] = None, auto_download: bool = False):
        await self.init_session()

        try:
            if names is None:
                names = self.scan_directory()

            if not names:
                print("❌ No torrent names found!")
                return self.results

            print(f"\n📊 {len(names)} unique names found\n")
            self.results['total'] = len(names)

            results = await self.process_names(list(names), concurrent=3)

            for result in results:
                name = result.get('name', 'Unknown')

                if 'error' in result:
                    print(f"  ❌ {result['error']}")
                    self.results['failed'].append({
                        'name': name,
                        'error': result['error']
                    })
                    continue

                if not result.get('found'):
                    print("  ⚠️  Not found")
                    self.results['skipped'].append(name)
                    continue

                title = result.get('title', name)
                torrent_id = result.get('id')
                size = result.get('size', 'Unknown')
                seeders = result.get('seeders', 0)

                print(f"  ✓ Found: {title}")
                print(f"    📦 {size} | 👥 {seeders} Seeders | ID: {torrent_id}")

                if not torrent_id:
                    print("    ⚠️  No torrent ID in response")
                    self.results['failed'].append({
                        'name': name,
                        'error': 'No torrent ID'
                    })
                    continue

                if auto_download:
                    print("    ⬇️  Downloading...")
                    if await self.download_torrent(torrent_id, name):
                        print(f"    ✓ Saved: {{name}}.torrent")
                    else:
                        print("    ❌ Download failed")
                        self.results['failed'].append({
                            'name': name,
                            'error': 'Download failed'
                        })
                        continue

                self.results['found'].append({
                    'name': name,
                    'title': title,
                    'id': torrent_id,
                    'size': size,
                    'seeders': seeders
                })

        finally:
            await self.close_session()

        return self.results

    def print_summary(self):
        print("\n" + "="*70)
        print("📊 SUMMARY")
        print("="*70)
        print(f"✓ Found:       {len(self.results['found'])}")
        print(f"❌ Failed:     {len(self.results['failed'])}")
        print(f"⚠️  Not found: {len(self.results['skipped'])}")
        print(f"Total:         {self.results['total']}")
        print("="*70)

        if self.results['failed']:
            print("\n❌ Failed items:")
            for item in self.results['failed'][:10]:
                print(f"  - {item['name']}: {item['error']}")
            if len(self.results['failed']) > 10:
                print(f"  ... and {len(self.results['failed']) - 10} more")

        if self.results['found']:
            print(f"\n✓ Found torrents ({len(self.results['found'])}):")
            output_file = self.output_dir / "torrent_urls.json"
            with open(output_file, 'w') as f:
                json.dump(self.results['found'], f, indent=2, ensure_ascii=False)
            print(f"  → Saved to: {output_file}")

            for item in self.results['found'][:5]:
                print(f"  - {item['name']}")
            if len(self.results['found']) > 5:
                print(f"  ... and {len(self.results['found']) - 5} more")


async def main():
    parser = argparse.ArgumentParser(
        description='Torrent Recovery Tool - Scan directory and download .torrent files'
    )
    parser.add_argument('source_dir', help='Source directory with torrent filenames')
    parser.add_argument('--api-key', required=True, help='API Key (get from your tracker)')
    parser.add_argument('--api-url', required=True, help='Full API base URL (get from API docs)')
    parser.add_argument('--browse-endpoint', default='/browse.php',
                        help='Browse/search endpoint path')
    parser.add_argument('--download-endpoint', default='https://torrent-syndikat.org/download.php',
                        help='Download endpoint URL')
    parser.add_argument('--output-dir', default=None, help='Output directory')
    parser.add_argument('--auto-download', action='store_true', help='Automatically download .torrent files')
    parser.add_argument('--concurrent', type=int, default=3, help='Number of concurrent requests (default: 3, max: 5)')

    args = parser.parse_args()

    print(f"""
╔═══════════════════════════════════════════════════════════════════════╗
║  🧲 TORRENT RECOVERY TOOL - TS-API Edition                           ║
║  Source: {args.source_dir}
║  API: {args.api_url}
╚═══════════════════════════════════════════════════════════════════════╝
""")

    scanner = TorrentRecoveryScanner(
        source_dir=args.source_dir,
        api_key=args.api_key,
        output_dir=args.output_dir,
        api_url=args.api_url,
        browse_endpoint=args.browse_endpoint,
        download_endpoint=args.download_endpoint
    )

    results = await scanner.recover(auto_download=args.auto_download)
    scanner.print_summary()


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print("""
Usage:
  python torrent-recovery.py /path/to/torrents --api-url "https://..." --api-key YOURKEY [options]

Examples:
  # Basic usage
  python torrent-recovery.py /home/user/Downloads --api-url "https://tracker.example.com/api_HASH/v1" --api-key SECRET_API_KEY

  # Auto-download with custom output dir
  python torrent-recovery.py /home/user/Downloads --api-url "https://tracker.example.com/api_HASH/v1" --api-key SECRET_API_KEY --output-dir ./recovered --auto-download

  # Custom endpoints (if your tracker uses different paths)
  python torrent-recovery.py /home/user/Downloads --api-url "https://tracker.example.com/api_HASH/v1" --api-key SECRET_API_KEY --browse-endpoint /search --download-endpoint /get

Required:
  --api-url URL              Full API base URL (check your tracker's API docs)
  --api-key KEY              Your API key from the tracker

Optional:
  --browse-endpoint PATH     Browse/search endpoint (default: /browse.php)
  --download-endpoint URL    Download endpoint URL (default: https://torrent-syndikat.org/download.php)
  --output-dir DIR           Output directory (default: source_dir)
  --auto-download            Automatically download .torrent files
  --concurrent N             Number of parallel requests (default: 3, max: 5)

IMPORTANT: Get the API URL from your tracker's official API documentation!
""")
    else:
        asyncio.run(main())
