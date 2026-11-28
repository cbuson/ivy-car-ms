"""Banco local por tema SICAR, com índice espacial e consulta limitada.
A fonte oficial deve ser obtida pelo operador no portal público (somente MS).
Não utiliza CAPTCHA automático, nem altera os arquivos originais.
"""
from pathlib import Path
import sqlite3, json, math, re, os, tempfile, hashlib, zipfile, shutil
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'data/local/sicar'
THEMES={
 'imovel':('Perímetros dos imóveis','AREA_IMOVEL','#b76b24'),
 'app':('Área de preservação permanente (APP)','APP','#21a88a'),
 'rl':('Reserva legal','RESERVA_LEGAL','#337b43'),
 'veg':('Remanescentes de vegetação nativa','VEGETACAO_NATIVA','#79a33b'),
 'consolidado':('Área consolidada','AREA_CONSOLIDADA','#d4a34b'),
 'restrito':('Uso restrito','USO_RESTRITO','#986740'),
 'servidao':('Servidão administrativa','SERVIDAO_ADMINISTRATIVA','#a76a91'),
 'hidrografia':('Hidrografia declarada','HIDROGRAFIA','#2889c9'),
 'pousio':('Área de pousio','AREA_POUSIO','#b3a257'),
}
LIMIT=500
MAX_BYTES=16*1024*1024
PORTAL='https://consulta.car.gov.br/'

def dbpath(theme):
    if theme not in THEMES: raise ValueError('Tema SICAR inválido.')
    return STORE/(theme+'.sqlite')

def connect_read(path):
    return sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)

def catalog():
    result=[]
    for theme,(name,code,color) in THEMES.items():
        entry={'theme':theme,'name':name,'code':code,'color':color,'count':None,'date':None,'available':False}
        path=dbpath(theme)
        if path.is_file():
            try:
                with __import__('contextlib').closing(connect_read(path)) as db:
                    m=json.loads(db.execute('SELECT value FROM metadata WHERE key=?',('record',)).fetchone()[0])
                    if m['theme']!=theme or m['count']<1: raise ValueError('Metadados incompatíveis.')
                    entry.update(count=m['count'],date=m['date'],available=True)
            except (ValueError,KeyError,TypeError,IndexError,sqlite3.Error): entry['error']='Banco local inválido; revise a importação.'
        result.append(entry)
    return result

def query(theme,raw):
    from sicar_federal import validate_bbox
    x,y,X,Y=validate_bbox(raw)
    path=dbpath(theme)
    if not path.is_file(): raise ValueError('Tema ainda não importado. Baixe o ZIP oficial de MS e execute IMPORTAR_SICAR_MS.bat.')
    with __import__('contextlib').closing(connect_read(path)) as db:
        # RTree selects candidates by envelope; no national query, no full layer transfer.
        rows=db.execute('SELECT f.payload FROM spatial s JOIN features f ON s.id=f.id WHERE s.minx<=? AND s.maxx>=? AND s.miny<=? AND s.maxy>=? LIMIT ?', (X,x,Y,y,LIMIT+1)).fetchall()
        if len(rows)>LIMIT: raise ValueError('Mais de 500 feições candidatas. Aproxime o mapa.')
        if sum(len(r[0].encode('utf-8')) for r in rows)>MAX_BYTES: raise ValueError('Resposta acima de 16 MiB. Aproxime o mapa.')
        return {'type':'FeatureCollection','features':[json.loads(r[0]) for r in rows],'numberMatched':len(rows),'selection':'envelope'}

def theme_matches(name):
    import unicodedata
    n=unicodedata.normalize('NFKD',Path(name).stem.upper()).encode('ascii','ignore').decode()
    n=re.sub(r'[^A-Z0-9]+','_',n).strip('_')
    aliases={
        'imovel':('AREA_IMOVEL','AREA_DO_IMOVEL','IMOVEIS_RURAIS'),
        'app':('APP','APPS','AREA_DE_PRESERVACAO_PERMANENTE'),
        'rl':('RESERVA_LEGAL','AREA_DE_RESERVA_LEGAL'),
        'veg':('VEGETACAO_NATIVA','REMANESCENTE_DE_VEGETACAO_NATIVA'),
        'consolidado':('AREA_CONSOLIDADA',), 'restrito':('USO_RESTRITO',),
        'servidao':('SERVIDAO_ADMINISTRATIVA',), 'hidrografia':('HIDROGRAFIA',),
        'pousio':('AREA_POUSIO','AREA_DE_POUSIO'),
    }
    return {k for k,names in aliases.items() if any(re.search(r'(?:^|_)'+a+r'(?:_|$)',n) for a in names)}

def archive_member(z):
    files=[n for n in z.namelist() if n.lower().endswith(('.shp','.gpkg'))]
    if len(files)!=1: raise ValueError('O ZIP deve conter um único tema (SHP ou GPKG).')
    return files[0]

def identify(path):
    path=Path(path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z: hits=theme_matches(archive_member(z)) or theme_matches(path.name)
    else:
        hits=theme_matches(path.name)
        if not hits and path.suffix.lower()=='.gpkg':
            import fiona
            hits=set().union(*(theme_matches(n) for n in fiona.listlayers(path)))
    if len(hits)!=1: raise ValueError('Nome de tema não reconhecido ou ambíguo: '+path.name)
    return next(iter(hits))

def import_file(path,theme,date,replace=False):
    # Heavy dependencies are only needed for the importer, not for the server.
    import fiona
    from shapely.geometry import shape, mapping
    from shapely.ops import transform, unary_union
    from shapely.validation import make_valid
    from shapely.prepared import prep
    from pyproj import Transformer, CRS
    from importar_car import ALLOW, validate_scope, sha
    if identify(path)!=theme: raise ValueError('O nome do arquivo não corresponde ao tema escolhido.')
    dest=dbpath(theme); STORE.mkdir(parents=True,exist_ok=True)
    if dest.exists() and not replace: raise ValueError('Tema já importado. Preserve a cópia anterior antes de substituir.')
    borders=json.loads((ROOT/'data/municipios_limites.geojson').read_text(encoding='utf-8'))['features']
    if len(borders)!=79: raise ValueError('Limite de referência incompleto.')
    border=unary_union([make_valid(shape(f['geometry'])) for f in borders]); prepared=prep(border)
    def valid_parts(g):
        if g.is_empty:return []
        if g.geom_type in ('Polygon','MultiPolygon','LineString','MultiLineString','Point','MultiPoint'):return [g]
        if hasattr(g,'geoms'):return [p for v in g.geoms for p in valid_parts(v)]
        return []
    counts={'lidas':0,'aceitas':0,'fora_ms':0,'sem_geometria':0,'reparadas':0,'recortadas':0}
    with tempfile.TemporaryDirectory(dir=STORE) as td:
        td=Path(td); src=path; tmp=td/'result.sqlite'
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as z:
                member=archive_member(z); src=td/Path(member).name; stem=str(Path(member).with_suffix(''))
                for n in z.namelist():
                    if n==member or (member.lower().endswith('.shp') and str(Path(n).with_suffix(''))==stem and Path(n).suffix.lower() in {'.dbf','.shx','.prj','.cpg'}):
                        with z.open(n) as a,(td/Path(n).name).open('wb') as b:shutil.copyfileobj(a,b)
        layer=None
        if src.suffix.lower()=='.gpkg':
            layers=fiona.listlayers(src)
            matches=[n for n in layers if theme_matches(n)=={theme}]
            if len(matches)==1: layer=matches[0]
            elif len(layers)==1 and not matches: layer=layers[0]
            else: raise ValueError('GPKG com múltiplas camadas ambíguas. Exporte um tema por arquivo.')
        db=sqlite3.connect(tmp)
        try:
            db.executescript('CREATE TABLE features(id INTEGER PRIMARY KEY,payload TEXT NOT NULL); CREATE VIRTUAL TABLE spatial USING rtree(id,minx,maxx,miny,maxy); CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT);')
            with fiona.open(src,layer=layer) as ds:
                if not ds.crs: raise ValueError('CRS ausente.')
                reproject=Transformer.from_crs(CRS.from_user_input(ds.crs),4326,always_xy=True).transform
                for f in ds:
                    counts['lidas']+=1
                    props={k.lower():v for k,v in dict(f['properties']).items() if k.lower() in ALLOW}
                    if not validate_scope(props):counts['fora_ms']+=1;continue
                    if not f['geometry']:counts['sem_geometria']+=1;continue
                    g=transform(reproject,shape(f['geometry']))
                    if not g.is_valid:g=make_valid(g);counts['reparadas']+=1
                    if g.is_empty or not prepared.intersects(g):counts['fora_ms']+=1;continue
                    if not prepared.covers(g):g=g.intersection(border);counts['recortadas']+=1
                    parts=valid_parts(g)
                    if theme!='hidrografia':parts=[v for v in parts if 'Polygon' in v.geom_type]
                    if not parts:counts['sem_geometria']+=1;continue
                    for part in parts:
                        bounds=part.bounds
                        if not all(math.isfinite(v) for v in bounds):raise ValueError('Coordenadas inválidas.')
                        counts['aceitas']+=1;i=counts['aceitas']; x,y,X,Y=bounds
                        payload=json.dumps({'type':'Feature','id':str(i),'properties':props,'geometry':mapping(part),'bbox':bounds},ensure_ascii=False,allow_nan=False,default=str,separators=(',',':'))
                        db.execute('INSERT INTO features VALUES (?,?)',(i,payload));db.execute('INSERT INTO spatial VALUES (?,?,?,?,?)',(i,x,X,y,Y))
                    if counts['lidas']%10000==0:print(f'{counts["lidas"]:,} registros lidos...',flush=True)
            if not counts['aceitas']:raise ValueError('Nenhuma geometria elegível em MS.')
            record={'theme':theme,'count':counts['aceitas'],'date':date,'source':PORTAL,'source_filename':path.name,'sha256_original':sha(path),'limite_ms_sha256':sha(ROOT/'data/municipios_limites.geojson'),'imported_at':datetime.now(timezone.utc).isoformat(),'counts':counts,'note':'Fonte declarada pelo operador; recorte ao limite de referência de MS; cobertura e redistribuição não auditadas.'}
            db.execute('INSERT INTO metadata VALUES (?,?)',('record',json.dumps(record,ensure_ascii=False)));db.commit()
            if db.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('Banco inválido.')
        finally:db.close()
        os.replace(tmp,dest)
    return record
