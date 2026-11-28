"""Consulta WFS seletiva, somente MS. Não é um espelho do SICAR."""
import json
import math
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import sicar_transport

URL = 'https://geoserver.car.gov.br/geoserver/sicar/wfs'
LAYER = 'sicar:sicar_imoveis_ms'
FIELDS = ('cod_imovel','status_imovel','dat_criacao','data_atualizacao','area','condicao','uf','municipio','cod_municipio_ibge','m_fiscal','tipo_imovel')
LIMIT = 500
MAX_BYTES = 16 * 1024 * 1024


def validate_bbox(raw):
    b = tuple(float(v) for v in raw.split(','))
    if len(b) != 4 or not all(math.isfinite(v) for v in b):
        raise ValueError('Extensão inválida.')
    x,y,X,Y = b
    if not (-180 <= x < X <= 180 and -90 <= y < Y <= 90 and X-x <= .65 and Y-y <= .65):
        raise ValueError('Aproxime o mapa: máximo de 0,65° por eixo.')
    if X < -58.25 or x > -50.8 or Y < -24.2 or y > -16.8:
        raise ValueError('Selecione uma área de Mato Grosso do Sul.')
    return b


def fetch(params):
    return sicar_transport.fetch(URL + '?' + urllib.parse.urlencode(params), MAX_BYTES)


def query(raw, request=fetch):
    b = validate_bbox(raw)
    spatial = "BBOX(geo_area_imovel," + ','.join(format(v,'.6f') for v in b) + ",'EPSG:4326')"
    base = {'service':'WFS','version':'2.0.0','request':'GetFeature','typeNames':LAYER,'CQL_FILTER':"uf='MS' AND "+spatial}
    root = ET.fromstring(request(dict(base, resultType='hits')))
    try:
        n = int(root.attrib['numberMatched'])
    except (KeyError, ValueError):
        raise ValueError('SICAR não informou a contagem de imóveis.')
    if n < 0 or n > LIMIT:
        raise ValueError(f'{n} imóveis encontrados. Reduza a área (máximo {LIMIT}).')
    if not n:
        return {'type':'FeatureCollection','features':[], 'numberMatched':0}
    x = json.loads(request(dict(base, outputFormat='application/json', srsName='EPSG:4326', count=LIMIT, propertyName=','.join((*FIELDS,'geo_area_imovel')))))
    fs = x.get('features')
    if x.get('type') != 'FeatureCollection' or not isinstance(fs,list) or len(fs) != n:
        raise ValueError('Resposta SICAR incompleta ou inconsistente. Consulte uma área menor.')
    clean = []
    for f in fs:
        p = f.get('properties') or {}
        g = f.get('geometry') or {}
        if p.get('uf') != 'MS' or not str(p.get('cod_imovel','')).startswith('MS-') or g.get('type') not in ('Polygon','MultiPolygon'):
            raise ValueError('Resposta fora do escopo ou geometria indisponível.')
        clean.append({'type':'Feature','geometry':{'type':g['type'],'coordinates':g['coordinates']},'properties':{k:p[k] for k in FIELDS if k in p}})
    return {'type':'FeatureCollection','features':clean,'numberMatched':n}
