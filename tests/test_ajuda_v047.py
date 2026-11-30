import csv, json, pathlib, re, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class AjudaTests(unittest.TestCase):
    def test_provenance(self):
        cat=json.loads((ROOT/'data/catalog.json').read_text()); online=json.loads((ROOT/'data/online-sources.json').read_text())
        with (ROOT/'docs/fontes_camadas.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
        self.assertEqual({x['id'] for x in rows},{x['id'] for x in cat+online}); self.assertEqual(sum(x['estado']=='local' for x in rows),50); self.assertEqual(sum(x['estado']=='servico_remoto_experimental' for x in rows),12)
        self.assertTrue(all(x['fonte'] and x['url'] for x in rows))
    def test_help_sections_and_cache(self):
        js=(ROOT/'help.js').read_text(); sections=json.loads(re.search(r'const sections=(.*);\n',js).group(1)); self.assertEqual(len({x[0] for x in sections}),len(sections))
        self.assertIn('bibliografia',{x[0] for x in sections}); self.assertIn('autores',{x[0] for x in sections})
        for p in ['help.js','assets/institucional/uems.jpeg','assets/institucional/ppgdrs.jpg','docs/bibliografia.html','docs/fontes_camadas.csv']:
            self.assertTrue((ROOT/p).is_file());self.assertIn("'./"+p,(ROOT/'service-worker.js').read_text())
        self.assertIn('v'+json.loads((ROOT/'VERSION.json').read_text())['version'], (ROOT/'index.html').read_text())
        by_id={x[0]:x[2] for x in sections}
        for section in ('inicio','car'):
            self.assertIn('Nota fundamental',by_id[section]); self.assertIn('serviço intermediário',by_id[section])
        self.assertIn('Vinicius Cruvinel Rego',by_id['car']); self.assertIn('51 tipos',by_id['car']); self.assertIn('18769',by_id['offline']); self.assertIn('20 MiB',by_id['offline'])
if __name__=='__main__':unittest.main()
