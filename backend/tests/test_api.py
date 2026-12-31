"""Run from repository root: python -m unittest discover -s backend/tests -v.
Tests use synthetic records and a temporary model; no private dataset needed.
"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from fastapi.testclient import TestClient
from backend.app.config import Settings
from backend.app.main import create_app
from backend.app.prediction import FEATURES
from backend.rag.assistant import Passage


class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.csv = root/'data.csv'
        cls.model = root/'model.joblib'
        cls.kb = root/'kb'
        cls.kb.mkdir()
        (cls.kb/'test.md').write_text('# Synthetic gaming evidence\nSource: https://example.com/source\n\nGame publisher choices and genre preferences can influence video game sales estimates. Historical sales observations do not establish causation.',encoding='utf-8')
        data = pd.DataFrame([
            ['Test A','PC','Action','A',2010,1.0,0.5,0.0,0.1,1.6],
            ['Test B','Wii','Sports','B',2012,0.4,0.2,0.2,0.0,0.8],
            ['Test C','PC','Action','A',2014,0.1,0.1,0.1,0.0,0.3],
            [None,'PC',None,'Unknown',None,0.1,0.0,0.0,0.0,0.1],
        ],columns=['Name','Platform','Genre','Publisher','Year_of_Release','NA_Sales','EU_Sales','JP_Sales','Other_Sales','Global_Sales'])
        data.to_csv(cls.csv,index=False)
        X = data.iloc[:2][FEATURES]
        pre = ColumnTransformer([('categorical',OneHotEncoder(handle_unknown='ignore'),['Genre','Platform','Publisher'])],remainder='passthrough')
        forest = RandomForestRegressor(n_estimators=5,random_state=42).fit(pre.fit_transform(X),np.log1p(data.iloc[:2]['Global_Sales']))
        joblib.dump({'model':forest,'preprocessor':pre,'features':FEATURES,'target_transform':'log1p','sklearn_version':sklearn.__version__},cls.model)
        cls.settings = Settings(data_path=cls.csv,model_path=cls.model,knowledge_dir=cls.kb,docs_dir=root,rag_enabled=False)
        cls.client = TestClient(create_app(cls.settings))

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def test_exploration(self):
        data = self.client.get('/api/insights?genre=Action').json()
        self.assertEqual(data['count'], 2)
        self.assertEqual(sum(b['count'] for b in data['distribution']), 2)
        self.assertIsNone(data['scores'][0]['correlation'])
        self.assertEqual(self.client.get('/api/insights?genre=Missing').json(), {'count':0})
        self.assertIsNone(self.client.get('/api/games?sort=User_Score').json()['items'][0]['User_Score'])

    def test_scores(self):
        from backend.app import analytics, insights
        path = self.csv.with_name('scores.csv')
        df = pd.read_csv(self.csv)
        df['Critic_Score'] = [100, 80, 60, -1]
        df['User_Score'] = ['tbd', '10', '11', '0']
        df.to_csv(path, index=False)
        critics, players = insights.explore(analytics.load_data(path))['scores']
        self.assertEqual(critics['bands'][-1]['count'], 2)
        self.assertGreater(critics['correlation'], 0)
        self.assertEqual(players['rated'], 2)

    def test_diagnostics(self):
        result = self.client.get('/api/diagnostics').json()
        self.assertEqual(result['count'], 1)
        self.assertAlmostEqual(result['baseline'], .9)
        self.assertEqual(result['points'][0]['actual'], .3)
        self.assertAlmostEqual(sum(x['value'] for x in result['importance']), 100, places=1)
        self.assertEqual(sum(b['count'] for b in result['errors']), 1)

    def test_health(self):
        self.assertTrue(self.client.get('/api/health').json()['model_file_present'])

    def test_readiness(self):
        self.assertEqual(self.client.get('/api/ready').json()['records'],4)
        missing = TestClient(create_app(Settings(data_path=self.csv,model_path=self.kb/'missing')))
        self.assertEqual(missing.get('/api/ready').status_code,503)

    def test_cors(self):
        headers={'Origin':'http://localhost:5173','Access-Control-Request-Method':'POST'}
        response=self.client.options('/api/predict',headers=headers)
        self.assertEqual(response.headers['access-control-allow-origin'],headers['Origin'])
        headers['Origin']='https://unexpected.example'
        self.assertEqual(self.client.options('/api/predict',headers=headers).status_code,400)

    def test_regional_leaderboard(self):
        result=self.client.get('/api/overview').json()
        self.assertAlmostEqual(result['publishers'][0]['NA_Sales'],1.1)
        self.assertEqual(result['top_games'][0]['EU_Sales'],0.5)

    def test_options(self):
        data = self.client.get('/api/options').json()
        self.assertEqual(data['genres'],['Action','Sports'])
        self.assertEqual(data['year_max'],2014)

    def test_overview_and_filters(self):
        data = self.client.get('/api/overview').json()
        self.assertEqual(data['kpis']['releases'],4)
        self.assertAlmostEqual(data['kpis']['global_sales'],2.8)
        self.assertEqual(data['kpis']['unknown_years'],1)
        self.assertEqual(data['kpis']['unique_titles'],3)
        self.assertEqual(self.client.get('/api/overview?genre=Action').json()['kpis']['releases'],2)
        self.assertEqual(self.client.get('/api/overview?year_from=2014').json()['kpis']['releases'],1)
        self.assertEqual(self.client.get('/api/overview?year_from=2014&year_to=2010').status_code,422)

    def test_empty_filter(self):
        data = self.client.get('/api/overview?genre=NoSuchGenre').json()
        self.assertEqual(data['kpis']['releases'],0)
        self.assertIsNone(data['kpis']['median_sales'])

    def test_search_sort_pagination(self):
        resp = self.client.get('/api/games?search=Test&sort=Global_Sales&order=asc&page_size=1&page=2').json()
        self.assertEqual(resp['total'],3)
        self.assertEqual(resp['items'][0]['Name'],'Test B')
        self.assertEqual(self.client.get('/api/games?sort=bogus').status_code,422)
        self.assertEqual(self.client.get('/api/games?search=%5B').json()['total'],0)

    def test_prediction_bundle_matches_direct_inference(self):
        req={'platform':'PC','genre':'Action','publisher':'A','year':2010}
        response=self.client.post('/api/predict',json=req)
        self.assertEqual(response.status_code,200)
        bundle=joblib.load(self.model)
        X=pd.DataFrame([['PC','Action',2010,'A']],columns=FEATURES)
        expected=np.expm1(bundle['model'].predict(bundle['preprocessor'].transform(X))[0])
        self.assertAlmostEqual(response.json()['estimated_sales_millions'],expected)
        response=self.client.post('/api/predict',json={**req,'platform':'New Console','year':2025})
        self.assertEqual(response.status_code,200)
        self.assertGreaterEqual(len(response.json()['warnings']),3)
        self.assertEqual(self.client.post('/api/predict',json={**req,'year':1900}).status_code,422)

    def test_rag_fallback_and_analytics(self):
        reply=self.client.post('/api/assistant',json={'question':'What factors influence game sales?'}).json()
        self.assertEqual(reply['mode'],'evidence_only')
        self.assertTrue(reply['sources'])
        reply=self.client.post('/api/assistant',json={'question':'Show historical sales for Action games'}).json()
        self.assertEqual(reply['mode'],'analytics')
        self.assertEqual(reply['analytics']['scope']['genre'],'Action')
        self.assertAlmostEqual(reply['analytics']['global_sales'],1.9)
        reply=self.client.post('/api/assistant',json={'question':'Explain quantum chemistry'}).json()
        self.assertEqual(reply['mode'],'out_of_scope')

    def test_numeric_and_unrelated_queries(self):
        for question,mode in [('How much did Action games sell in 2010?', 'analytics'),
                              ('How many atoms are in water?', 'out_of_scope')]:
            reply=self.client.post('/api/assistant',json={'question':question}).json()
            self.assertEqual(reply['mode'],mode)
            if mode=='analytics':
                self.assertAlmostEqual(reply['analytics']['global_sales'],1.6)

    def test_rag_generated_contract(self):
        settings=Settings(data_path=self.csv,model_path=self.model,knowledge_dir=self.kb,docs_dir=Path(self.tmp.name),rag_enabled=True)
        client=TestClient(create_app(settings))
        with patch('backend.rag.assistant.semantic_retrieve',return_value=[Passage('Test source','https://example.com/source','Historical data is limited.')]), patch('backend.rag.assistant.generate',return_value='Historical data is limited [1].'):
            reply=client.post('/api/assistant',json={'question':'Explain game sales limitations'}).json()
        self.assertEqual(reply['mode'],'rag')
        self.assertEqual(reply['sources'][0]['id'],1)

    def test_missing_artifact(self):
        client=TestClient(create_app(Settings(data_path=self.csv,model_path=Path(self.tmp.name)/'absent.joblib',knowledge_dir=self.kb,docs_dir=self.kb,rag_enabled=False)))
        self.assertEqual(client.get('/api/prediction/options').status_code,503)
        client=TestClient(create_app(Settings(data_path=Path(self.tmp.name)/'absent.csv',model_path=self.model,knowledge_dir=self.kb,docs_dir=self.kb,rag_enabled=False)))
        self.assertEqual(client.get('/api/overview').status_code,503)

if __name__=='__main__': unittest.main()
