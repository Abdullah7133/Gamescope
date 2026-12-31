"""Real LangChain and FAISS with deterministic HTTP responses. No account needed."""
import os
from unittest import TestCase
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from backend.app.config import Settings
from backend.app.main import create_app
from backend.rag import assistant, gemini


@patch.dict(os.environ, {'GEMINI_API_KEY':'test-only','GEMINI_CHAT_MODEL':'gemini-3.1-flash-lite'})
class HostedTests(TestCase):
    def setUp(self):
        assistant._vector_store.cache_clear()
        gemini._recent.clear()
        self.addCleanup(assistant._vector_store.cache_clear)
        self.addCleanup(gemini._recent.clear)
        self.client = TestClient(create_app(Settings(rag_provider='gemini',rag_enabled=True)))
        self.answer = 'Game sales have limitations [1].'
        self.calls = []

    def fake(self,url,headers,json,**kwargs):
        self.calls.append(url)
        self.assertEqual(headers['x-goog-api-key'],'test-only')
        self.assertNotIn('test-only',url)
        if url.endswith('gemini-embedding-2:batchEmbedContents'):
            data = {'embeddings':[{'values':[1.0]*768} for item in json['requests']]}
        else:
            self.assertTrue(url.endswith('gemini-3.1-flash-lite:generateContent'))
            self.assertIn('[1]',json['contents'][0]['parts'][0]['text'])
            data = {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':self.answer}]}}]}
        return httpx.Response(200,json=data,request=httpx.Request('POST',url))

    def ask(self):
        return self.client.post('/api/assistant',json={'question':'What factors influence game sales?'}).json()

    def test_index_reuse(self):
        with patch.object(gemini.httpx,'post',side_effect=self.fake):
            result=self.ask()
            self.assertEqual(result['mode'],'rag')
            self.assertTrue(result['sources'])
            count=len(self.calls)
            self.assertEqual(self.ask()['mode'],'rag')
            self.assertEqual(len(self.calls)-count,2)
            self.assertNotIn('test-only',str(result))

    def test_invalid_answer(self):
        with patch.object(gemini.httpx,'post',side_effect=self.fake):
            for self.answer in ('Unsupported [999].','Sales were 987654321 million [1].','No citations.'):
                self.assertEqual(self.ask()['mode'],'evidence_only')

    def test_no_key(self):
        with patch.dict(os.environ,{'GEMINI_API_KEY':''}), patch.object(gemini.httpx,'post') as call:
            self.assertEqual(self.ask()['mode'],'evidence_only')
            call.assert_not_called()

    def test_rate_limit(self):
        with patch.object(gemini.httpx,'post') as call:
            for _ in range(5):
                gemini.reserve_question()
            self.assertEqual(self.ask()['mode'],'evidence_only')
            call.assert_not_called()

    def test_remote_failure(self):
        with patch.object(gemini.httpx,'post',return_value=httpx.Response(429,request=httpx.Request('POST',gemini.BASE))):
            result=self.ask()
            self.assertEqual(result['mode'],'evidence_only')
            self.assertTrue(result['sources'])
