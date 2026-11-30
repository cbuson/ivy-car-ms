import unittest, pathlib, re, json
ROOT=pathlib.Path(__file__).resolve().parents[1]
class ArchitectureTests(unittest.TestCase):
    def test_chapter(self):
        js=(ROOT/'help.js').read_text()
        sections=dict((a,c) for a,b,c in json.loads(re.search(r'const sections=(.*);\n',js).group(1)))
        text=sections['arquitetura']
        for term in ['GitHub Pages','IndexedDB','SICAR federal','CAR-MS estadual','CORS','modo avião','8 MiB','500 feições','50 camadas','não implica custo zero','Exercício','docs/arquitetura_tecnologica.html']:
            self.assertIn(term.lower(),text.lower())
        for term in ['Android','iPhone/iPad','Computador']:
            self.assertIn(term,sections['offline'])
        standalone=(ROOT/'docs/arquitetura_tecnologica.html').read_text()
        self.assertIn('ivy-arch-device',standalone)
        self.assertIn('Exercício',standalone)
    def test_cache_and_version(self):
        sw=(ROOT/'service-worker.js').read_text()
        self.assertRegex(sw, r"ivy-car-v\d+-core(?:-[\w-]+)?")
        self.assertIn('ivy-car-v061-layers',sw)
        self.assertIn("'./docs/arquitetura_tecnologica.html'",sw)
        index=(ROOT/'index.html').read_text()
        for resource in re.findall(r'(?:src|href)="([^"#]+\?v=[\w-]+)"',index):
            self.assertIn("'./"+resource+"'",sw)
        self.assertIn('v'+json.loads((ROOT/'VERSION.json').read_text())['version'],index)
if __name__=='__main__': unittest.main()
