import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import public_app

PARAMS = {
    'service': 'WFS', 'version': '1.0.0', 'request': 'GetFeature',
    'typeName': 'sicar:sicar_imoveis_ms', 'outputFormat': 'application/json',
    'srsName': 'EPSG:4674', 'maxFeatures': '2',
    'propertyName': 'cod_imovel,geom', 'bbox': '-54.6,-20.6,-54.5,-20.5',
}


class PublicCache(unittest.TestCase):
    def ask(self, params):
        result = {}
        def start(status, headers):
            result.update(status=status, headers=dict(headers))
        public_app.query({'QUERY_STRING': urlencode(params)}, start)
        return result

    def setUp(self):
        public_app._CACHE.clear()
        public_app._CACHE_SIZE = 0

    @patch('public_app.sicar_gateway.fetch')
    def test_positive_reply_reused_and_then_refetched(self, fetch):
        fetch.return_value = (b'{"features":[{}]}', 'application/json')
        with patch('public_app.monotonic', return_value=100):
            self.assertEqual(self.ask(PARAMS)['headers']['X-IVY-Cache'], 'MISS')
            reordered = dict(reversed(list(PARAMS.items())))
            self.assertEqual(self.ask(reordered)['headers']['X-IVY-Cache'], 'HIT')
            self.assertEqual(fetch.call_count, 1)
        with patch('public_app.monotonic', return_value=161):
            self.assertEqual(self.ask(PARAMS)['headers']['X-IVY-Cache'], 'MISS')
            self.assertEqual(fetch.call_count, 2)

    @patch('public_app.sicar_gateway.fetch')
    def test_empty_or_at_limit_not_reused(self, fetch):
        for body in (b'{"features":[]}', b'{"features":[{},{}]}'):
            fetch.return_value = (body, 'application/json')
            for _ in range(2):
                self.assertEqual(self.ask(PARAMS)['headers']['X-IVY-Cache'], 'MISS')
        self.assertEqual(fetch.call_count, 4)
