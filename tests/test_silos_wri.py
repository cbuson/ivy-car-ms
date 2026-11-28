import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from baixar_silos_wri import transform,verify,nonnegative
class WriTest(unittest.TestCase):
 def test_filter(self):
  b=[(-55,-21,-54,-20,[[[-55,-21],[-54,-21],[-54,-20],[-55,-20],[-55,-21]]],'Teste')]
  row=dict(cda='TESTE',uf='MS',lat=-20.5,lon=-54.5,basis='observed',geom_method='registered',capacity_t=100,operator='não copiar')
  fs,r,n=transform([row,row,dict(row,uf='MT'),dict(row,lat=0),dict(row,geom_method='geocoded')],b)
  self.assertEqual((len(fs),len(r),n),(1,3,4));self.assertEqual(fs[0]['properties']['capacidade_t'],100);self.assertNotIn('operator',fs[0]['properties'])
 def test_verify(self):
  with self.assertRaises(ValueError):verify(b'PAR1invalidPAR1')
 def test_missing(self):self.assertIsNone(nonnegative(None));self.assertIsNone(nonnegative(float('nan')));self.assertIsNone(nonnegative(-1));self.assertEqual(nonnegative(0),0)
if __name__=='__main__':unittest.main()
