import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sicar_gateway as g
from urllib.parse import urlsplit,parse_qs
class Gateway(unittest.TestCase):
    def base(self,layer=g.PERIM,request='GetFeature'):
        return {k:[v] for k,v in dict(service='WFS',version='1.0.0',request=request,typeName=layer).items()}
    def q(self,layer=g.PERIM):
        return dict(self.base(layer), **{'outputFormat':['application/json'],'srsName':['EPSG:4674'],'maxFeatures':['201'],'propertyName':['cod_imovel,geom'],'CQL_FILTER':["cod_imovel IN ('MS-5002704-"+'A'*32+"')"]})
    def test_51(self):self.assertEqual(len(g.THEMES),51)
    def test_perimeter(self):self.assertEqual(urlsplit(g.build(self.q())).hostname,'geoserver.car.gov.br')
    def test_theme(self):self.assertEqual(urlsplit(g.build(self.q('consulta_publica:arl_proposta'))).hostname,'consulta.car.gov.br')
    def test_schema(self):self.assertIn('DescribeFeatureType',g.build(self.base(request='DescribeFeatureType')))
    def test_reject(self):
        for k,v in [('typeName','sicar:sicar_imoveis_mt'),('propertyName','cod_imovel,cpf'),('CQL_FILTER',"cod_imovel IN ('MT-5100000-"+'A'*32+"')"),('CQL_FILTER','INCLUDE'),('maxFeatures','9999')]:
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):g.build(dict(self.q(), **{k:[v]}))
    def test_bbox(self):
        q=self.q();q.pop('CQL_FILTER');q['bbox']=['-54.6,-20.6,-54.3,-20.3'];self.assertIn('bbox',parse_qs(urlsplit(g.build(q)).query))
        q['bbox']=['-56,-24,-51,-17'];self.assertRaises(ValueError,g.build,q)
    def test_theme_requires_code(self):
        q=self.q('consulta_publica:vegetacao_nativa');q.pop('CQL_FILTER');q['bbox']=['-54.6,-20.6,-54.3,-20.3'];self.assertRaises(ValueError,g.build,q)
if __name__=='__main__':unittest.main()

class ViewFilterTests(unittest.TestCase):
    def test_view_theme_filter(self):
        import sicar_gateway as g
        theme=next(iter(g.THEMES)); code='MS-5002704-'+'A'*32
        q={k:[v] for k,v in dict(service='WFS',version='1.0.0',request='GetFeature',typeName='consulta_publica:'+theme,outputFormat='application/json',srsName='EPSG:4674',maxFeatures='501',propertyName='geom,cod_imovel',CQL_FILTER="cod_imovel IN ('"+code+"') AND BBOX(geom,-54.65,-20.56,-54.53,-20.4,'EPSG:4674')").items()}
        self.assertIn('consulta.car.gov.br',g.build(q))
        for f in [q['CQL_FILTER'][0].replace('-54.65','-60'),q['CQL_FILTER'][0].replace('BBOX(geom','BBOX(cpf'),q['CQL_FILTER'][0]+' OR 1=1']:
            bad=dict(q,CQL_FILTER=[f])
            with self.assertRaises(ValueError):g.build(bad)
