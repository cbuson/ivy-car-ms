import json, pathlib, unittest, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from atualizar_simbologia import parse_renderer
class CartografiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.cat=json.loads((ROOT/'data/catalog.json').read_text())
    def test_catalog(self):
        self.assertEqual(len(self.cat),50)
        for m in self.cat:
            self.assertTrue(m['description'] and m['url'] and m['source'] and m['date'])
            fs=json.loads((ROOT/m['file']).read_text())['features'];self.assertEqual(len(fs),m['count'])
            self.assertEqual(m['default'],m['id'] in ('municipios_limites','municipios_sedes'))
            if 'symbology' in m:
                t=m['symbology'];classes={c['value'] for c in t['classes']}
                for f in fs:
                    v=f['properties'].get(t['field']);k='null' if v is None else str(v).lower() if isinstance(v,bool) else str(int(v)) if isinstance(v,float) and v.is_integer() else str(v)
                    self.assertIn(k,classes)
    def test_wells(self):
        fs=json.loads((ROOT/'data/pocos_siagas_ms.geojson').read_text())['features']; self.assertEqual(len(fs),3877);self.assertEqual(len({f['properties']['codigo_siagas'] for f in fs}),3877)
        self.assertTrue(all(f['geometry']['type']=='Point' for f in fs));self.assertTrue(any(f['properties']['profundidade_m'] is not None for f in fs))
    def test_official_renderer_formats(self):
        fs=[{'properties':{'classe':'A'}},{'properties':{'classe':'B'}}];r={'type':'uniqueValue','field1':'classe','uniqueValueGroups':[{'classes':[{'label':'A oficial','values':[['A']],'symbol':{'style':'esriSFSSolid','color':[255,0,94,255]}},{'label':'B oficial','values':[['B']],'symbol':{'style':'esriSFSSolid','color':[0,10,20,255]}}]}]};f,c=parse_renderer(r,fs);self.assertEqual(f,'classe');self.assertEqual(c[0]['color'],'#ff005e');self.assertFalse(c[0]['provisional'])
        with self.assertRaises(ValueError):parse_renderer(r,fs+[{'properties':{'classe':'C'}}])
    def test_original_routes_and_stats(self):
        # Reference originals checked during build; no recomputation required.
        old=json.loads((ROOT/'docs/rotas_esquematicas_origem.geojson').read_text())['features']
        now=json.loads((ROOT/'data/rotas_culturais_propostas.geojson').read_text())['features']
        pending=json.loads((ROOT/'data/rotas_pendentes.json').read_text())
        self.assertEqual(len(old),33);self.assertEqual(len(now),32);self.assertEqual(len(pending),1)
        self.assertEqual({f['properties']['id'] for f in old},{f['properties']['id'] for f in now}|{x['id'] for x in pending})
        self.assertEqual(next(f for f in old if f['properties']['id']=='ROTA-INST-001'),next(f for f in now if f['properties']['id']=='ROTA-INST-001'))
        self.assertTrue(all(f['properties']['ajuste_maximo_ponto_km']<=3 for f in now if f['properties']['id']!='ROTA-INST-001'))
if __name__=='__main__':unittest.main()
