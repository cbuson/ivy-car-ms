"""Importação de uma camada CAR oficial já baixada. Sem consultas automáticas.
Requer Python, Fiona, Shapely e PyProj. Preserva original fora da distribuição.
"""
import argparse, hashlib, json, re, tempfile, zipfile, os
from pathlib import Path
from datetime import datetime, timezone
import fiona
from shapely.geometry import shape, mapping, MultiPolygon
from shapely.ops import transform, unary_union
from shapely.validation import make_valid
from pyproj import Transformer, CRS
ROOT = Path(__file__).resolve().parents[1]
THEMES = {'imovel':'Imóveis rurais','app':'APP','rl':'Reserva legal','veg':'Vegetação nativa','consolidado':'Área consolidada','restrito':'Uso restrito','servidao':'Servidão administrativa'}
ALLOW = {'cod_imovel','codigosicar','numerocar','cod_municipio_ibge','municipio','uf','cod_uf','status_imovel','situcaocadastro','area','area_ha','m_fiscal','tipo_imovel','dat_criacao','data_atualizacao','classe','carid','objectid','cod_tema','nom_tema','ind_status','des_condic','mod_fiscal','num_area','cod_mun','nom_mun','nom_uf','ind_tipo'}
CODE_KEYS = {'cod_imovel','codigosicar'}
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def polygonal(g):
    if g.geom_type=='Polygon': return g
    if g.geom_type=='MultiPolygon': return g
    if hasattr(g,'geoms'):
        parts=[polygonal(x) for x in g.geoms]; parts=[x for x in parts if not x.is_empty]
        return unary_union(parts) if parts else MultiPolygon([])
    return MultiPolygon([])
def validate_scope(p):
    for k in CODE_KEYS:
        v=str(p.get(k) or '').strip().upper()
        if re.match(r'^[A-Z]{2}[-.]',v) and not v.startswith('MS-') and not v.startswith('MS.'): return False
    for k in ('uf','nom_uf','cod_uf'):
        v=str(p.get(k) or '').strip().upper()
        if v and v not in {'MS','MATO GROSSO DO SUL','50'}: return False
    for k in ('cod_municipio_ibge','cod_mun'):
        v=str(p.get(k) or '').strip()
        if re.fullmatch(r'\d{7}',v) and not v.startswith('50'): return False
    return True
def convert(src, out, border, layer=None):
    counts={'lidas':0,'aceitas':0,'fora_ms':0,'sem_poligono':0,'reparadas':0,'recortadas':0}
    with fiona.open(src, layer=layer) as ds, out.open('w',encoding='utf-8') as fp:
        if not ds.crs: raise ValueError('CRS ausente: não é possível assumir WGS84.')
        reproj=Transformer.from_crs(CRS.from_user_input(ds.crs),4326,always_xy=True).transform
        fp.write('{"type":"FeatureCollection","features":[')
        for f in ds:
            counts['lidas']+=1
            props={k.lower():v for k,v in dict(f['properties']).items() if k.lower() in ALLOW}
            if not validate_scope(props): counts['fora_ms']+=1; continue
            if not f['geometry']: counts['sem_poligono']+=1; continue
            g=transform(reproj,shape(f['geometry']))
            if not g.is_valid: g=make_valid(g); counts['reparadas']+=1
            g=polygonal(g)
            if g.is_empty: counts['sem_poligono']+=1; continue
            if not border.intersects(g): counts['fora_ms']+=1; continue
            if not border.covers(g):
                g=polygonal(g.intersection(border)); counts['recortadas']+=1
            if g.is_empty: counts['fora_ms']+=1; continue
            if counts['aceitas']: fp.write(',')
            counts['aceitas']+=1
            json.dump({'type':'Feature','id':str(counts['aceitas']),'properties':props,'geometry':mapping(g),'bbox':list(g.bounds)},fp,ensure_ascii=False,allow_nan=False,default=str,separators=(',',':'))
        fp.write(']}')
    if counts['aceitas']==0: raise ValueError('Nenhum polígono elegível de MS; catálogo não alterado.')
    return counts

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('arquivo',type=Path);p.add_argument('--fonte',required=True,choices=['federal','estadual']);p.add_argument('--tema',required=True,choices=THEMES);p.add_argument('--data-fonte',required=True,help='Data de referência oficial (ou desconhecida)');p.add_argument('--origem',required=True,help='URL oficial ou referência verificável');p.add_argument('--camada',help='Nome da camada dentro de GPKG ou caminho SHP dentro do ZIP');p.add_argument('--confirmar',action='store_true',help='Confirma procedência e autorização de uso local; não autoriza redistribuição');a=p.parse_args()
    if not a.confirmar: p.error('Confirme procedência e autorização de uso local com --confirmar.')
    original=a.arquivo.resolve(); id=f'car_{a.fonte}_{a.tema}'; dest=ROOT/'data'/f'{id}.geojson'; cat=ROOT/'data/catalog.json'
    if dest.exists(): raise FileExistsError('Camada já existe. Preserve a versão antes de substituir.')
    borders=json.loads((ROOT/'data/municipios_limites.geojson').read_text())['features']
    if len(borders)!=79: raise ValueError('Limite de referência incompleto.')
    border=unary_union([polygonal(make_valid(shape(x['geometry']))) for x in borders]);
    with tempfile.TemporaryDirectory(dir=ROOT/'data') as td:
        td=Path(td); src=original; layer=a.camada; tmp=td/'result.geojson'
        if zipfile.is_zipfile(original):
            with zipfile.ZipFile(original) as z:
                candidates=[n for n in z.namelist() if n.lower().endswith('.shp')];
                if layer: candidates=[n for n in candidates if n==layer]
                if len(candidates)!=1: raise ValueError('Selecione um SHP com --camada. Encontrados: '+str(candidates))
                src=td/Path(candidates[0]).name; stem=str(Path(candidates[0]).with_suffix(''))
                for n in z.namelist():
                    if str(Path(n).with_suffix(''))==stem and Path(n).suffix.lower() in {'.shp','.shx','.dbf','.prj','.cpg'}:
                        with z.open(n) as r,(td/Path(n).name).open('wb') as w:
                            import shutil; shutil.copyfileobj(r,w)
                layer=None
        counts=convert(src,tmp,border,layer)
        record={'id':id,'group':'CAR federal' if a.fonte=='federal' else 'CAR estadual','name':THEMES[a.tema],'color':'#477ab3' if a.fonte=='federal' else '#478558','count':counts['aceitas'],'source':'SICAR / federal' if a.fonte=='federal' else 'CAR-MS / IMASUL','url':a.origem,'date':a.data_fonte,'file':f'data/{id}.geojson','default':False,'note':'Importação de arquivo declarado oficial pelo operador. Recorte ao limite de referência de MS; não comprova regularidade. Não somar com a outra fonte. Cobertura e redistribuição pendentes de auditoria.','license':'Termos da fonte; uso local confirmado pelo operador, redistribuição não validada.'}
        c=json.loads(cat.read_text()); c.append(record); cat_tmp=td/'catalog.json';cat_tmp.write_text(json.dumps(c,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        log={'camada':id,'origem':a.origem,'data_fonte':a.data_fonte,'data_importacao':datetime.now(timezone.utc).isoformat(),'sha256_original':sha(original),'sha256_geojson':sha(tmp),'contagens':counts,'limite_ms_sha256':sha(ROOT/'data/municipios_limites.geojson'),'publicacao':'pendente','calculos':'não executados'}
        logdest=ROOT/'docs'/f'aquisicao_{id}.json'; logdest.write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8'); os.replace(tmp,dest); os.replace(cat_tmp,cat)
        print(json.dumps(log,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
