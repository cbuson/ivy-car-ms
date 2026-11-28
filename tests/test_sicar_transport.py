import sys, ssl, urllib.error, unittest, subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sicar_transport as t
URL='https://geoserver.car.gov.br/geoserver/sicar/ows?service=WFS'
TLS=urllib.error.URLError(ssl.SSLError('handshake failure'))
class Transport(unittest.TestCase):
    def test_normal(self):
        with patch.object(t,'python_fetch',return_value=b'ok'),patch.object(t,'curl_fetch') as curl:
            self.assertEqual(t.fetch(URL,100),b'ok');curl.assert_not_called()
    def test_fallback(self):
        with patch.object(t,'python_fetch',side_effect=TLS),patch.object(t,'windows_curl',return_value='curl.exe'),patch.object(t,'curl_fetch',return_value=b'ok') as curl:
            self.assertEqual(t.fetch(URL,100),b'ok');curl.assert_called_once()
    def test_tls12(self):
        with patch.object(t,'python_fetch',side_effect=TLS),patch.object(t,'windows_curl',return_value='curl.exe'),patch.object(t,'curl_fetch',side_effect=[t.CurlError(35,'handshake'),b'ok']) as curl:
            self.assertEqual(t.fetch(URL,100),b'ok');self.assertTrue(curl.call_args.kwargs['tls12'])
    def test_no_curl(self):
        with patch.object(t,'python_fetch',side_effect=TLS),patch.object(t,'windows_curl',return_value=None):
            with self.assertRaises(urllib.error.URLError):t.fetch(URL,100)
    def test_no_retry_http(self):
        with patch.object(t,'python_fetch',side_effect=urllib.error.HTTPError(URL,503,'unavailable',{},None)),patch.object(t,'curl_fetch') as curl:
            with self.assertRaises(urllib.error.HTTPError):t.fetch(URL,100)
            curl.assert_not_called()
    def test_no_retry_dns(self):
        with patch.object(t,'python_fetch',side_effect=urllib.error.URLError('dns')),patch.object(t,'curl_fetch') as curl:
            with self.assertRaises(urllib.error.URLError):t.fetch(URL,100)
            curl.assert_not_called()
    def test_allowlist(self):
        for url in ['http://geoserver.car.gov.br/geoserver/sicar/ows','https://other.com/geoserver/ows','https://geoserver.car.gov.br@other.com/geoserver/ows','https://geoserver.car.gov.br/private']:
            with self.assertRaises(ValueError):t.fetch(url,100)
    def test_limit(self):
        with patch.object(t,'python_fetch',return_value=b'x'*101):
            with self.assertRaises(ValueError):t.fetch(URL,100)
    def test_curl_args(self):
        def run(args,**kwargs):
            self.assertEqual(args[1],'-q')
            for invalid in ['-k','--insecure','--location','--ssl-no-revoke']:
                self.assertNotIn(invalid,args)
            self.assertEqual(args[args.index('--proto')+1],'=https')
            self.assertEqual(args[args.index('--tls-max')+1],'1.2')
            Path(args[args.index('--output')+1]).write_bytes(b'ok')
            return subprocess.CompletedProcess(args,0,b'200',b'')
        with patch.object(t.subprocess,'run',side_effect=run):self.assertEqual(t.curl_fetch('curl.exe',URL,100,5,True),b'ok')
    def test_curl_redirect_rejected(self):
        with patch.object(t.subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'302',b'')):
            with self.assertRaises(urllib.error.HTTPError):t.curl_fetch('curl.exe',URL,100,5)
if __name__=='__main__':unittest.main()
