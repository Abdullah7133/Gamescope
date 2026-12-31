"""Container entry point. Optional downloads use operator-supplied URLs and pinned digests."""
import hashlib
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

import httpx
import uvicorn

from .config import Settings


def provision(kind: str, destination: Path):
    url = os.getenv(f'GAMESCOPE_{kind}_URL', '').strip()
    digest = os.getenv(f'GAMESCOPE_{kind}_SHA256', '').strip().lower()
    if not url and not digest:
        return  # Local mode uses the existing read-only file.
    if urlsplit(url).scheme != 'https' or not urlsplit(url).hostname or not re.fullmatch('[a-f0-9]{64}', digest):
        raise RuntimeError(f'{kind} requires a direct HTTPS URL and a full SHA-256 digest.')
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as file:
            tmp = Path(file.name)
            checksum = hashlib.sha256()
            with httpx.stream('GET', url, timeout=90, follow_redirects=False) as response:
                if response.status_code != 200:
                    raise RuntimeError(f'{kind} download returned HTTP {response.status_code}. Check the direct URL.')
                for part in response.iter_bytes(1024 * 1024):
                    file.write(part)
                    checksum.update(part)
        if checksum.hexdigest() != digest:
            raise RuntimeError(f'{kind} checksum mismatch. Refusing to use downloaded file.')
        tmp.replace(destination)
    except httpx.HTTPError:
        raise RuntimeError(f'{kind} download failed. Check private storage connectivity.') from None
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def main():
    config = Settings.from_env()
    provision('DATA', config.data_path)
    provision('MODEL', config.model_path)
    uvicorn.run('backend.app.main:app', host='0.0.0.0', port=int(os.getenv('PORT', '8000')))


if __name__ == '__main__':
    main()
