import csv, io, json, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import adquirir_agua_logistica as a

class AcquisitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.bounds=a.boundaries(a.ROOT)
    def test_known_ms_and_outside(self):
        self.assertEqual(a.municipality(-54.581666,-20.444722,self.bounds),'Campo Grande')
        self.assertIsNone(a.municipality(-47.9,-15.8,self.bounds))
    def test_well_fields_and_missing(self):
        raw=b'well_id,municipality,aquifer,coordinate_quality,source,latitude,longitude\n100,Campo Grande,Serra Geral,OK,test,-20.444722,-54.581666\n101,Other,,OK,test,-15.8,-47.9\n102,Campo Grande,,OK,test,-20.44,-54.58\n'
        fs,rej,n=a.wells(raw,{'100':{'construction':{'depth_current_m':'86'},'hydraulics':{'static_level_current_m':'5'}}},self.bounds)
        self.assertEqual((len(fs),len(rej),n),(2,1,3));self.assertEqual(fs[0]['properties']['profundidade_m'],86);self.assertIsNone(fs[1]['properties']['profundidade_m']);self.assertEqual(fs[0]['bbox'],[-54.581666,-20.444722,-54.581666,-20.444722])
    def test_storage_unit_duplicates_and_filter(self):
        b='UF;CDA;Município;Latitude;Longitude;Capacidade estática;Unidade;CPF\nMS;A1;Campo Grande;-20,444722;-54,581666;1.200,50;t;123\nMS;A1;Campo Grande;-20,444722;-54,581666;1.200,50;t;123\nMS;A1;Campo Grande;-20,444722;-54,581666;200;m3;123\nMT;A2;Other;-20,444722;-54,581666;100;t;123\n'.encode()
        fs,rej,n,cols=a.storage(b,self.bounds)
        self.assertEqual((len(fs),len(rej),n),(2,2,4));self.assertEqual(fs[0]['properties']['capacidade_t'],1200.5);self.assertIsNone(fs[1]['properties']['capacidade_t']);self.assertNotIn('CPF',fs[0]['properties'])
    def test_storage_schema_error(self):
        with self.assertRaises(ValueError): a.storage(b'UF;CDA\nMS;A1\n',self.bounds)
    def test_catalog_only_after_valid_data(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'root';raw=Path(t)/'raw'; m={'id':'pocos_siagas_ms','name':'Teste'}
            with patch.object(a,'RAW',raw):
                with self.assertRaises(ValueError):a.save_layer(root,m,[],{})
                self.assertFalse((root/'data/camadas_locais.json').exists())
                a.save_layer(root,m,[a.feature('1',-54.58,-20.44,{})],{})
                cat=json.loads((root/'data/camadas_locais.json').read_text());self.assertEqual(cat[0]['count'],1);self.assertFalse(cat[0]['default']);self.assertTrue((root/cat[0]['file']).exists())
if __name__=='__main__':unittest.main()
