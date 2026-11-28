"""Bounded, read-only SICAR WFS relay for the loopback development server."""
import json, re, math, urllib.request, urllib.parse, urllib.error, xml.etree.ElementTree as ET, socket, ssl
from pathlib import Path
import sicar_transport
ROOT=Path(__file__).resolve().parents[1]
THEMES={r['id'] for r in json.loads((ROOT/'data/sicar-online-themes.json').read_text(encoding='utf-8'))}
PERIM='sicar:sicar_imoveis_ms'
FIELDS={'cod_imovel','status_imovel','tipo_imovel','condicao','area','area_ha','m_fiscal','uf','municipio','cod_municipio_ibge','dat_criacao','data_atualizacao','nom_tema','area_tema','num_area'}
CODE=r'MS-50\d{5}-[A-F0-9]{32}'
FILTER=re.compile(r"cod_imovel IN \((?:'"+CODE+r"')(?:,'"+CODE+r"'){0,14}\)")
MAX=8*1024*1024
GEOM=r'(?:the_geom|geom|geometry|geo_[a-z0-9_]{1,64})'
NUM=r'-?\d{1,3}(?:\.\d{1,8})?'
VIEW_FILTER=re.compile(r"(.+) AND BBOX\(("+GEOM+r"),("+NUM+r"),("+NUM+r"),("+NUM+r"),("+NUM+r"),'EPSG:4674'\)")

def check_box(vals):
    try:x,y,X,Y=map(float,vals)
    except ValueError:raise ValueError('Extensão inválida.')
    if not all(map(math.isfinite,(x,y,X,Y))) or not (-58.25<=x<X<=-50.8 and -24.2<=y<Y<=-16.8 and X-x<=.651 and Y-y<=.651):raise ValueError('Aproxime o mapa em MS.')

def build(params):
    if any(len(v)!=1 for v in params.values()):raise ValueError('Parâmetro repetido.')
    q={k:v[0] for k,v in params.items()}; t=q.get('typeName','')
    if t==PERIM: url='https://geoserver.car.gov.br/geoserver/sicar/ows'
    elif t.startswith('consulta_publica:') and t[len('consulta_publica:'):] in THEMES:url='https://consulta.car.gov.br/geoserver/ows'
    else:raise ValueError('Camada fora do catálogo MS.')
    if q.get('service')!='WFS' or q.get('version')!='1.0.0':raise ValueError('Protocolo inválido.')
    base={'service','version','request','typeName'}
    if q.get('request')=='DescribeFeatureType':
        if set(q)!=base:raise ValueError('Parâmetros de esquema inválidos.')
    elif q.get('request')=='GetFeature':
        if set(q)-base-{'outputFormat','srsName','maxFeatures','propertyName','bbox','CQL_FILTER'}:raise ValueError('Parâmetro não permitido.')
        if q.get('outputFormat')!='application/json' or q.get('srsName')!='EPSG:4674':raise ValueError('Formato ou CRS inválido.')
        cap=201 if t==PERIM else 501
        if not q.get('maxFeatures','').isdigit() or not 1<=int(q['maxFeatures'])<=cap:raise ValueError('Limite inválido.')
        fields=q.get('propertyName','').split(',')
        # Only selected public fields and conventional geometry identifiers.
        if len(fields)>25 or 'cod_imovel' not in fields or any(f not in FIELDS and not re.fullmatch(r'(?:the_geom|geom|geometry|geo_[a-z0-9_]{1,64})',f) for f in fields):raise ValueError('Campos não permitidos.')
        if ('bbox' in q)==('CQL_FILTER' in q):raise ValueError('Informe uma seleção.')
        if 'bbox' in q:
            if t!=PERIM:raise ValueError('Temas exigem código CAR.')
            try:x,y,X,Y=map(float,q['bbox'].split(','))
            except ValueError:raise ValueError('Extensão inválida.')
            if not all(map(math.isfinite,(x,y,X,Y))) or not (-58.25<=x<X<=-50.8 and -24.2<=y<Y<=-16.8 and X-x<=.651 and Y-y<=.651):raise ValueError('Aproxime o mapa em MS.')
        else:
            f=q['CQL_FILTER']
            if not FILTER.fullmatch(f):
                m=VIEW_FILTER.fullmatch(f)
                if t==PERIM or not m or not (FILTER.fullmatch(m.group(1)) or m.group(1)=="cod_imovel LIKE 'MS-50%'") or m.group(2) not in fields:raise ValueError('Código CAR ou filtro espacial inválido.')
                check_box(m.groups()[2:])
    else:raise ValueError('Operação inválida.')
    return url+'?'+urllib.parse.urlencode(q)

class WFSQueryError(ValueError):
    pass

def fetch(params):
    url=build(params)
    raw=sicar_transport.fetch(url,MAX)
    if len(raw)>MAX:raise ValueError('Resposta acima de 8 MiB. Reduza a seleção.')
    if params['request']==['DescribeFeatureType']:
        return raw,'application/xml; charset=utf-8'
    if raw.lstrip().startswith(b'<'):
        try:
            tree=ET.fromstring(raw); msg=' '.join((e.text or '').strip() for e in tree.iter() if e.tag.split('}')[-1] in ('ExceptionText','ServiceException'))[:250]
        except ET.ParseError: msg=''
        raise WFSQueryError('GeoServer retornou erro XML'+(': '+msg if msg else '.'))
    obj=json.loads(raw)
    if obj.get('type')!='FeatureCollection' or not isinstance(obj.get('features'),list):raise ValueError('Resposta WFS inválida.')
    for f in obj['features']:
        p=f.get('properties') or {}; f['properties']={k:v for k,v in p.items() if k in FIELDS and isinstance(v,(str,int,float,bool,type(None)))}
    return json.dumps(obj,ensure_ascii=False).encode(),'application/json; charset=utf-8'
