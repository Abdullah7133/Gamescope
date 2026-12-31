"""Exercise actual LangChain/FAISS against a fake local Ollama HTTP endpoint.
No model download or real LLM inference; skip if optional RAG packages are absent.
"""
import importlib.util
from unittest.mock import patch
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from backend.app.config import Settings
from backend.rag.assistant import ask, _vector_store

HAS_RAG = all(importlib.util.find_spec(m) is not None for m in ('langchain_ollama','langchain_community','langchain_text_splitters','faiss'))

class FakeOllama(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_POST(self):
        payload=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path == '/api/embed':
            texts=payload['input'] if isinstance(payload['input'],list) else [payload['input']]
            result={'model':payload['model'],'embeddings':[[1.0,0.2,0.3,0.4] for _ in texts]}
        elif self.path == '/api/chat':
            result={'model':payload['model'],'message':{'role':'assistant','content':'Historical game sales estimates have limitations [1].'},'done':True,'done_reason':'stop'}
        else:
            self.send_error(404); return
        content=(json.dumps(result)+'\n').encode()
        self.send_response(200)
        self.send_header('Content-Type','application/x-ndjson' if self.path=='/api/chat' else 'application/json')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers(); self.wfile.write(content)

@unittest.skipUnless(HAS_RAG,'Optional LangChain/FAISS dependencies are not installed')
class RAGIntegrationTest(unittest.TestCase):
    @patch.dict('os.environ',{'OLLAMA_API_KEY':''})
    def test_full_pipeline_protocol(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),FakeOllama)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            with tempfile.TemporaryDirectory() as root:
                p=Path(root); (p/'source.md').write_text('# Game sales limitations\nSource: https://example.com/test\n\nHistorical game sales are incomplete. Estimates should be interpreted with caution.',encoding='utf-8')
                settings=Settings(knowledge_dir=p,docs_dir=p,ollama_url=f'http://127.0.0.1:{server.server_port}',rag_enabled=True)
                result=ask('Explain game sales prediction limitations',settings)
                self.assertEqual(result['mode'],'rag')
                self.assertIn('[1]',result['answer'])
                self.assertEqual(result['sources'][0]['title'],'Game sales limitations')
        finally:
            _vector_store.cache_clear(); server.shutdown(); server.server_close(); thread.join(timeout=2)
