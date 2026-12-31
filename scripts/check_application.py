"""Verify a running local or hosted GameScope API using real artifacts."""
import argparse
from urllib.parse import urlsplit
import httpx


def verify(client, require_rag=False):
    def request(path, payload=None):
        response = client.get(path) if payload is None else client.post(path,json=payload)
        if response.status_code != 200:
            raise SystemExit(f'{path} returned HTTP {response.status_code}. Check service logs and setup.')
        return response.json()

    ready = request('/api/ready')
    overview = request('/api/overview')
    if ready['records'] < 1 or ready['records'] != overview['kpis']['releases']:
        raise SystemExit('Record count mismatch between readiness and dashboard.')
    print('Dataset and model loaded. Release records:', ready['records'])
    games = request('/api/games?page_size=1')
    if len(games['items']) != 1 or games['total'] != ready['records']:
        raise SystemExit('Game library count mismatch.')
    prediction = request('/api/predict', dict(platform='PS4', genre='Action', publisher='Ubisoft', year=2015))
    print('PS4 / Action / Ubisoft / 2015, million copies:', prediction['estimated_sales_millions'])
    response = request('/api/assistant', dict(question='Show historical sales for Action games'))
    action = request('/api/overview?genre=Action')['kpis']
    if response['mode'] != 'analytics' or response['analytics']['global_sales'] != action['global_sales']:
        raise SystemExit('Assistant and dashboard disagree on Action sales.')
    print('Assistant matched the dashboard for Action sales.')
    if require_rag:
        answer = request('/api/assistant',dict(question='What factors influence video game sales?'))
        if answer['mode'] != 'rag' or not answer['sources']:
            raise SystemExit('Full generation unavailable. Received mode ' + answer['mode'] + '. Check Ollama settings.')
        print('Generated response with sources. Review the cited evidence in the UI.')
    print('Application checks passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url',default='http://127.0.0.1:8000')
    parser.add_argument('--rag',action='store_true',help='Require a generated response with citations.')
    args = parser.parse_args()
    if urlsplit(args.url).path not in ('','/'):
        parser.error('Use the backend origin without /api.')
    with httpx.Client(base_url=args.url,timeout=180) as client:
        verify(client,args.rag)
