"""Optional Google Gemini REST adapter. The key stays in the server environment."""
import os
import re
from collections import deque
from threading import Lock
from time import monotonic

import httpx
import numpy as np
from langchain_core.embeddings import Embeddings

BASE = 'https://generativelanguage.googleapis.com/v1beta/models/'
_recent = deque()
_guard = Lock()


def reserve_question():
    """Process-wide ceiling for the public demo, before embedding or generating."""
    with _guard:
        now = monotonic()
        while _recent and now - _recent[0] >= 60:
            _recent.popleft()
        if len(_recent) >= 5:
            raise RuntimeError('Demo capacity reached')
        _recent.append(now)


def request(model, method, payload):
    key = os.getenv('GEMINI_API_KEY', '').strip()
    if not key or not re.fullmatch(r'[a-zA-Z0-9._-]+', model):
        raise ValueError('Check Gemini configuration')
    response = httpx.post(f'{BASE}{model}:{method}', headers={'x-goog-api-key': key},
                          json=payload, timeout=35, follow_redirects=False)
    response.raise_for_status()
    return response.json()


class GeminiEmbeddings(Embeddings):
    model = 'gemini-embedding-2'

    def _embed(self, texts):
        vectors = []
        for start in range(0, len(texts), 64):
            batch = texts[start:start+64]
            payload = {'requests': [
                {'model': 'models/' + self.model, 'content': {'parts': [{'text': text}]},
                 'outputDimensionality': 768} for text in batch]}
            data = request(self.model, 'batchEmbedContents', payload)
            values = np.asarray([item['values'] for item in data['embeddings']], dtype=np.float32)
            if values.shape != (len(batch), 768) or not np.isfinite(values).all() or (np.linalg.norm(values,axis=1)==0).any():
                raise ValueError('Invalid embedding response')
            vectors.extend(values.tolist())
        return vectors

    def embed_documents(self, texts):
        return self._embed(['title: none | text: ' + text for text in texts])

    def embed_query(self, text):
        return self._embed(['task: question answering | query: ' + text])[0]


def complete(system, prompt):
    model = os.getenv('GEMINI_CHAT_MODEL', '').strip().removeprefix('models/') or 'gemini-3.1-flash-lite'
    result = request(model, 'generateContent', {
        'systemInstruction': {'parts': [{'text':system}]},
        'contents': [{'role':'user', 'parts':[{'text':prompt}]}],
        'generationConfig': {'maxOutputTokens': 1024}
    })
    from .assistant import SafetyBlock
    if result.get('promptFeedback', {}).get('blockReason'):
        raise SafetyBlock()
    candidate = result['candidates'][0]
    if candidate.get('finishReason') not in ('STOP', 'MAX_TOKENS'):
        raise SafetyBlock()
    if candidate.get('finishReason') != 'STOP':
        raise ValueError('Incomplete generation')
    return ''.join(p.get('text','') for p in candidate['content']['parts'] if not p.get('thought'))
