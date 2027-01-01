"""Real LangChain and FAISS with deterministic HTTP responses. No account needed."""
import os
from unittest import TestCase
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from backend.app.config import Settings
from backend.app.main import create_app
from backend.rag import assistant, gemini


@patch.dict(os.environ, {'GAMESCOPE_RAG_RETRIEVAL':'semantic','GAMESCOPE_RAG_BACKUP':'','GEMINI_API_KEY':'test-only','GEMINI_CHAT_MODEL':'gemini-3.1-flash-lite'})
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

    def test_embedding_failure_still_calls_gemini(self):
        def respond(url, **kwargs):
            if 'batchEmbedContents' in url:
                return httpx.Response(404, request=httpx.Request('POST',url))
            return self.fake(url, **kwargs)
        with patch.object(gemini.httpx, 'post', side_effect=respond):
            result = self.ask()
            self.assertEqual(result['provider'], 'gemini')
            self.assertTrue(result['sources'])

    @patch.dict(os.environ, {'GAMESCOPE_RAG_BACKUP':'grok', 'XAI_API_KEY':'other-key',
                             'XAI_CHAT_MODEL':'test-model','GAMESCOPE_RAG_RETRIEVAL':'local'})
    def test_opt_in_grok(self):
        def respond(url, headers, json, **kwargs):
            self.calls.append(url)
            if url.startswith(gemini.BASE):
                self.assertEqual(headers, {'x-goog-api-key':'test-only'})
                return httpx.Response(429, request=httpx.Request('POST',url))
            self.assertEqual(url, 'https://api.x.ai/v1/chat/completions')
            self.assertEqual(headers, {'Authorization':'Bearer other-key'})
            self.assertIn('[1]', json['messages'][1]['content'])
            data = {'choices':[{'finish_reason':'stop','message':{'content':self.answer}}]}
            return httpx.Response(200, json=data, request=httpx.Request('POST',url))
        with patch.object(gemini.httpx, 'post', side_effect=respond):
            result = self.ask()
            self.assertEqual(result['provider'], 'grok')
            self.assertEqual(len(self.calls), 2)
            self.assertNotIn('other-key', str(result))
            self.answer = 'No valid source [999].'
            self.assertEqual(self.ask()['mode'], 'evidence_only')
            self.assertEqual(len(gemini._recent), 2)

    @patch.dict(os.environ, {'GAMESCOPE_RAG_BACKUP':'grok','GAMESCOPE_RAG_RETRIEVAL':'local'})
    def test_no_backup_after_block(self):
        response = httpx.Response(200, json={'promptFeedback':{'blockReason':'SAFETY'}},
                                  request=httpx.Request('POST',gemini.BASE))
        with patch.object(gemini.httpx,'post',return_value=response), patch('backend.rag.grok.complete') as backup:
            self.assertEqual(self.ask()['mode'],'evidence_only')
            backup.assert_not_called()

    @patch.dict(os.environ, {'GAMESCOPE_RAG_RETRIEVAL':'local','GAMESCOPE_RAG_BACKUP':''})
    def test_local_retrieval_grouped_citations(self):
        self.answer = 'Sales have limitations [1, 2].'
        with patch.object(gemini.httpx,'post',side_effect=self.fake):
            self.assertEqual(self.ask()['answer'],'Sales have limitations [1] [2].')
            self.assertEqual(len(self.calls),1)
