"""Testes sem rede; nenhuma geometria fictícia entra no catálogo."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from sicar_federal import query, validate_bbox, LAYER

BBOX='-54.7,-20.7,-54.4,-20.4'
HITS=b'<wfs:FeatureCollection xmlns:wfs="http://www.opengis.net/wfs/2.0" numberMatched="1" numberReturned="0"/>'

class FederalTests(unittest.TestCase):
    def test_filters_and_privacy(self):
        payload={'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Polygon','coordinates':[[[-54.6,-20.6],[-54.5,-20.6],[-54.5,-20.5],[-54.6,-20.6]]]},'properties':{'uf':'MS','cod_imovel':'MS-TESTE','area':1,'cpf':'SINTETICO'}}]}
        calls=[]
        def mock(params):
            calls.append(params)
            return HITS if params.get('resultType')=='hits' else json.dumps(payload).encode()
        result=query(BBOX,mock)
        self.assertEqual(len(result['features']),1)
        self.assertNotIn('cpf',result['features'][0]['properties'])
        self.assertEqual(len(calls),2)
        self.assertTrue(all(c['typeNames']==LAYER and "uf='MS'" in c['CQL_FILTER'] for c in calls))
        self.assertEqual(calls[1]['count'],500)
        self.assertEqual(calls[1]['srsName'],'EPSG:4326')
        payload['features'][0]['properties']['uf']='MT'
        with self.assertRaises(ValueError): query(BBOX,mock)
        payload['features']=[]
        with self.assertRaises(ValueError): query(BBOX,mock)
    def test_over_limit(self):
        calls=[]
        def mock(p):
            calls.append(p)
            return HITS.replace(b'numberMatched="1"',b'numberMatched="501"')
        with self.assertRaises(ValueError): query(BBOX,mock)
        self.assertEqual(len(calls),1)
    def test_zero(self):
        self.assertEqual(query(BBOX,lambda p:HITS.replace(b'numberMatched="1"',b'numberMatched="0"'))['features'],[])
    def test_bbox(self):
        self.assertEqual(len(validate_bbox(BBOX)),4)
        for raw in ['-60,-25,-50,-15','nan,0,1,1','-48,-15,-47.9,-14.9','1,2,3','-54,-20,-55,-21']:
            with self.assertRaises(ValueError): validate_bbox(raw)

if __name__=='__main__': unittest.main()
