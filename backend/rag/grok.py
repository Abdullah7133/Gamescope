"""Optional xAI chat. Only send retrieved passages and the current question."""
import os
import httpx


def complete(system, prompt):
    key = os.getenv('XAI_API_KEY', '').strip()
    model = os.getenv('XAI_CHAT_MODEL', '').strip()
    if not key or not model:
        raise ValueError('Missing xAI configuration')
    response = httpx.post(
        'https://api.x.ai/v1/chat/completions',
        headers={'Authorization': 'Bearer ' + key},
        json={'model': model, 'max_tokens': 1024, 'messages': [
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': prompt}]},
        timeout=25, follow_redirects=False)
    response.raise_for_status()
    choice = response.json()['choices'][0]
    if choice.get('finish_reason') != 'stop':
        raise ValueError('Incomplete generation')
    return choice['message']['content']
