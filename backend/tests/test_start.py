import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import httpx

from backend.app.start import provision


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'artifact'
        self.path.write_bytes(b'original')

    @patch.dict(os.environ, {'GAMESCOPE_DATA_URL':'', 'GAMESCOPE_DATA_SHA256':''})
    def test_local_mode(self):
        provision('DATA', self.path)
        self.assertEqual(self.path.read_bytes(), b'original')

    @patch.dict(os.environ, {'GAMESCOPE_MODEL_URL':'https://example.invalid/model',
                             'GAMESCOPE_MODEL_SHA256':hashlib.sha256(b'export').hexdigest()})
    @patch('backend.app.start.httpx.stream')
    def test_verified_download(self, stream):
        stream.return_value.__enter__.return_value = httpx.Response(200,content=b'export')
        provision('MODEL', self.path)
        self.assertEqual(self.path.read_bytes(), b'export')

    @patch.dict(os.environ, {'GAMESCOPE_MODEL_URL':'https://example.invalid/model',
                             'GAMESCOPE_MODEL_SHA256':'0'*64})
    @patch('backend.app.start.httpx.stream')
    def test_reject_mismatch(self, stream):
        stream.return_value.__enter__.return_value = httpx.Response(200,content=b'changed')
        with self.assertRaisesRegex(RuntimeError,'checksum'):
            provision('MODEL',self.path)
        self.assertEqual(self.path.read_bytes(),b'original')
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
