"""Aquisição local de poços SIAGAS (PIH MS) e importação de CSV público SICARM.
Sem dependências externas. Não modifica as estatísticas nem os arquivos CAR.
"""
import argparse, csv, hashlib, io, json, math, re, sys, unicodedata, urllib.request, webbrowser
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT.parent/'IVY-CAR-DADOS'/'agua_logistica'
REF='01377f2abb1feae1e05f63c0cbde7aeb8bcd3ace'
BASE=f'https://raw.githubusercontent.com/cbuson/pih-ms/{REF}/'
CANON='data/derived/evidence/E01_pocos_canonicos.csv'
CANON_SHA='38f56f85194f9d3b11fef4c54cc7c97c261090c2'
SHARDS='docs/data/well_details_shards/'
CONAB='https://www.gov.br/pt-br/servicos/obter-informacoes-sobre-a-rede-armazenadora-brasileira'

def sha(b): return hashlib.sha256(b).hexdigest()
def atomic(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_bytes(b); tmp.replace(p)
def write_json(p,obj): atomic(p,json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8'))
def gitsha(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def download(path,expected=None):
    dest=RAW/'pih-ms'/REF/path
    if dest.exists():
        b=dest.read_bytes()
        if expected is None or gitsha(b)==expected: return b
    with urllib.request.urlopen(urllib.request.Request(BASE+path,headers={'User-Agent':'IVY-CAR/0.4.2'}),timeout=30) as r:
        b=r.read(10_000_001)
    if len(b)>10_000_000: raise ValueError('Arquivo excede limite de segurança')
    if expected and gitsha(b)!=expected: raise ValueError('Hash Git não confere: '+path)
    atomic(dest,b); return b

def normalized(s): return re.sub(r'[^a-z0-9]+','',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower())
def num(v):
    if v is None or str(v).strip()=='': return None
    s=str(v).strip().replace('\u00a0','').replace(' ','')
    if ',' in s: s=s.replace('.','').replace(',','.')
    try: x=float(s); return x if math.isfinite(x) else None
    except ValueError: return None

def ring_contains(x,y,ring):
    inside=False
    for a,b in zip(ring,ring[1:]+ring[:1]):
        ax,ay=a[:2]; bx,by=b[:2]
        cross=(x-ax)*(by-ay)-(y-ay)*(bx-ax)
        if abs(cross)<1e-10 and min(ax,bx)-1e-9<=x<=max(ax,bx)+1e-9 and min(ay,by)-1e-9<=y<=max(ay,by)+1e-9: return True
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: inside=not inside
    return inside

def boundaries(root):
    fc=json.loads((root/'data/municipios_limites.geojson').read_text(encoding='utf-8'))
    if len(fc['features'])!=79: raise ValueError('Esperados 79 municípios no limite de referência.')
    out=[]
    for f in fc['features']:
        g=f['geometry']; polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []
        for p in polys:
            xs,ys=zip(*[xy[:2] for xy in p[0]])
            out.append((min(xs),min(ys),max(xs),max(ys),p,f['properties']['MUNICIPIO']))
    return out

def municipality(x,y,bounds):
    if x is None or y is None or not (-59<x<-50 and -25<y<-16): return None
    for a,b,c,d,p,name in bounds:
        if a<=x<=c and b<=y<=d and ring_contains(x,y,p[0]) and not any(ring_contains(x,y,r) for r in p[1:]): return name
    return None

def feature(id,x,y,props): return {'type':'Feature','id':str(id),'properties':props,'geometry':{'type':'Point','coordinates':[x,y]},'bbox':[x,y,x,y]}

def wells(canonical,details,bounds):
    rows=list(csv.DictReader(io.StringIO(canonical.decode('utf-8-sig')))); required={'well_id','municipality','aquifer','coordinate_quality','source','latitude','longitude'}
    if not rows or not required<=set(rows[0]): raise ValueError('Esquema SIAGAS inesperado.')
    features=[]; seen=set(); rejected=[]
    for r in rows:
        id=r['well_id'].strip(); x=num(r['longitude']); y=num(r['latitude']); m=municipality(x,y,bounds)
        if not m or not id.isdigit() or id in seen:
            rejected.append({'id':id,'motivo':'fora do limite cartográfico / coordenada inválida' if not m else 'identificador inválido ou duplicado'}); continue
        seen.add(id); d=details.get(id,{})
        s=d.get('summary',{}); c=d.get('construction',{}); h=d.get('hydraulics',{}); dates=d.get('dates',{})
        props={'codigo_siagas':id,'municipio_declarado':r['municipality'] or None,'municipio_cartografico':m,'latitude':y,'longitude':x,'aquifero':r['aquifer'] or None,'qualidade_coordenada':r['coordinate_quality'] or None,'natureza':s.get('nature'),'situacao':s.get('situation'),'uso_da_agua':s.get('use_water'),'profundidade_m':num(c.get('depth_current_m')),'nivel_estatico_m':num(h.get('static_level_current_m')),'nivel_dinamico_m':num(h.get('dynamic_level_current_m')),'capacidade_especifica_registrada':num(h.get('specific_capacity_current')),'vazao_estabilizada_sgb2024_valor':num(h.get('stabilized_yield_sgb2024')),'data_teste_sgb2024':h.get('test_date_sgb2024'),'data_perfuracao':dates.get('drilling_date_current'),'data_cadastro':dates.get('registration_date_current'),'fonte_registro':r['source'],'detalhes_tecnicos': 'disponíveis em parte' if d else 'não obtidos'}
        features.append(feature(id,x,y,props))
    return features,rejected,len(rows)

def save_layer(root,meta,features,report):
    if not features: raise ValueError('Nenhuma feição válida; camada anterior preservada.')
    catfile=root/'data/camadas_locais.json'
    cat=json.loads(catfile.read_text(encoding='utf-8')) if catfile.exists() else []
    if not isinstance(cat,list): raise ValueError('Catálogo local inválido.')
    meta=dict(meta,count=len(features),default=False)
    # Conteúdo com nome versionado: o catálogo nunca aponta para arquivo parcialmente gravado.
    fc={'type':'FeatureCollection','features':features}; payload=json.dumps(fc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8'); digest=sha(payload)
    meta['file']=f'data/local/{meta["id"]}-{digest[:16]}.geojson'
    atomic(root/meta['file'],payload)
    report.update({'camada':meta['id'],'registros_publicados_localmente':len(features),'sha256_geojson':digest,'gerado_utc':datetime.now(timezone.utc).isoformat()})
    write_json(RAW/(meta['id']+'-relatorio.json'),report)
    write_json(catfile,[m for m in cat if m['id']!=meta['id']]+[meta])
    print(f'OK: {meta["name"]} — {len(features)} registros. Recarregue o IVY CAR.')

def acquire_wells(root,only_basic=False):
    b=download(CANON,CANON_SHA)
    details={}; failures=[]; hashes={CANON:sha(b)}
    if not only_basic:
        for i in range(64):
            path=SHARDS+f'{i:02}.json'
            print(f'Fichas técnicas {i+1}/64...',flush=True)
            try:
                raw=download(path); obj=json.loads(raw)
                if not isinstance(obj,dict) or any(not str(k).isdigit() or int(k)%64!=i or not isinstance(v,dict) or str(v.get('well_id'))!=k for k,v in obj.items()): raise ValueError('Estrutura das fichas inválida')
                details.update(obj);hashes[path]=sha(raw)
            except Exception as exc:
                failures.append({'arquivo':path,'erro':str(exc)})
                print('Ficha não obtida:',exc,flush=True)
                if len(failures)>=3: print('Interrompendo detalhes após três falhas; mantendo dados básicos.');break
    fs,rej,n=wells(b,details,boundaries(root))
    if n!=3877: raise ValueError(f'Esperados 3877 registros da revisão fixa; encontrados {n}.')
    count_detail=sum(f['properties']['detalhes_tecnicos']!='não obtidos' for f in fs)
    meta={'id':'pocos_siagas_ms','group':'Água','name':'Poços cadastrados — SIAGAS','color':'#1976b8','source':'SGB/SIAGAS; extração histórica organizada em PIH MS por Carlos Busón Buesa e Sandra Garcia Gabas','url':'https://siagasweb.sgb.gov.br/','date':'SIAGAS MS 14/08/2026; revisão PIH MS '+REF[:12],'note':f'{n} registros de origem; {len(rej)} excluídos por controle territorial/identificador. Fichas complementares em {count_detail} pontos. Valores ausentes não são zero. Vazão e capacidade específica mantidas como valores registrados quando a unidade não está confirmada. Não indica disponibilidade hídrica nem outorga. Limite municipal simplificado do protótipo.','license':'Dados SGB/SIAGAS: termos da fonte original; conteúdos originais PIH MS CC BY-NC-SA 4.0. Uso local de desenvolvimento; revisar permissões antes da redistribuição.'}
    save_layer(root,meta,fs,{'fonte':BASE+CANON,'commit':REF,'sha256_arquivos':hashes,'registros_origem':n,'excluidos':rej,'detalhes_disponiveis':count_detail,'falhas_detalhes':failures,'fichas_solicitadas':not only_basic})

ALIASES={'uf':['uf','estado','sigla uf','unidade da federacao'],'municipio':['municipio','nome municipio','cidade'],'latitude':['latitude','lat','latitude decimal'],'longitude':['longitude','lon','lng','long','longitude decimal'],'cda':['cda','codigo do armazem','codigo armazem','codigo unidade armazenadora','codigo da unidade armazenadora'],'tipo':['tipo de armazenagem','tipo armazenagem','tipo de armazem','tipo','tipo de unidade'],'capacidade':['capacidade estatica','capacidade estatica t','capacidade estatica toneladas','capacidade estatica ton','capacidade t','capacidade toneladas','capacidade armazenagem','capacidade'],'unidade':['unidade','unidade de medida','unidade capacidade'],'situacao':['situacao cadastral','situacao','status','situacao credenciamento'],'nome':['nome da unidade armazenadora','nome unidade armazenadora','nome armazem','nome do armazem']}

def read_csv(raw):
    for encoding in ('utf-8-sig','cp1252'):
        try: txt=raw.decode(encoding);break
        except UnicodeDecodeError: continue
    else: raise ValueError('Codificação não reconhecida.')
    dialect=csv.Sniffer().sniff(txt[:16000],delimiters=';,\t')
    reader=csv.DictReader(io.StringIO(txt),dialect=dialect); rows=list(reader)
    return reader.fieldnames or [],rows

def storage(raw,bounds,overrides=None):
    headers,rows=read_csv(raw); keymap={normalized(k):k for k in headers}; cols={k:next((keymap[normalized(a)] for a in names if normalized(a) in keymap),None) for k,names in ALIASES.items()}
    for k,v in (overrides or {}).items():
        if k not in cols or v not in headers: raise ValueError('Mapeamento inválido: '+k+'='+v)
        cols[k]=v
    for k in ('latitude','longitude','cda'):
        if cols[k] is None: raise ValueError('Campo obrigatório não reconhecido: '+k+'. Colunas: '+', '.join(headers)+'. Use --coluna '+k+'=NOME_EXATO.')
    def get(r,k): return (r.get(cols[k]) or '').strip() if cols.get(k) else ''
    fs=[]; rejects=[]; seen=set()
    for i,r in enumerate(rows,2):
        uf=normalized(get(r,'uf'))
        if uf and uf not in ('ms','matogrossodosul','50'): rejects.append({'linha':i,'motivo':'UF diferente de MS'});continue
        x,y=num(get(r,'longitude')),num(get(r,'latitude'));m=municipality(x,y,bounds);id=get(r,'cda')
        if not m or not id: rejects.append({'linha':i,'motivo':'sem CDA ou coordenada válida dentro de MS'});continue
        cap=get(r,'capacidade'); unit=get(r,'unidade')
        if not unit and normalized(cols.get('capacidade') or '') in ('capacidadeestaticat','capacidadeestaticatoneladas','capacidadeestaticaton','capacidadet','capacidadetoneladas'):unit='t'
        v=num(cap); tonnes=v if normalized(unit) in ('t','ton','tonelada','toneladas') and v is not None and v>=0 else None
        props={'codigo_cda':id,'municipio_declarado':get(r,'municipio') or None,'municipio_cartografico':m,'latitude':y,'longitude':x,'nome_unidade':get(r,'nome') or None,'tipo_armazenagem':get(r,'tipo') or None,'capacidade_valor_registrado':cap or None,'unidade_capacidade':unit or None,'capacidade_t':tonnes,'situacao_cadastral':get(r,'situacao') or None,'fonte':'CONAB / SICARM — exportação fornecida pelo operador'}
        identity=json.dumps(props,sort_keys=True,ensure_ascii=False)
        if identity in seen: rejects.append({'linha':i,'motivo':'linha idêntica repetida'});continue
        seen.add(identity);fs.append(feature(f'{id}-{i}',x,y,props))
    return fs,rejects,len(rows),cols

def import_storage(root,path,overrides=None):
    raw=Path(path).read_bytes(); fs,rej,n,cols=storage(raw,boundaries(root),overrides)
    meta={'id':'armazens_sicarm_ms','group':'Logística','name':'Silos e armazéns agrícolas — SICARM','color':'#d17b23','source':'CONAB/SICARM — arquivo público selecionado pelo operador','url':CONAB,'date':'Importação '+datetime.now().strftime('%Y-%m-%d')+'; data de referência da exportação a confirmar','note':f'{n} linhas de origem; {len(rej)} descartadas. Sem validação de completude. CDA repetidos não idênticos são mantidos; não somar capacidades sem verificar a unidade de registro. Capacidade em toneladas apenas quando a unidade é explícita. Não representa estoque atual.','license':'Condições da fonte CONAB; verificar redistribuição antes da publicação.'}
    save_layer(root,meta,fs,{'sha256_arquivo':sha(raw),'arquivo':Path(path).name,'registros_origem':n,'excluidos':rej,'mapeamento':cols,'fonte':CONAB})

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    w=sub.add_parser('pocos');w.add_argument('--somente-basico',action='store_true'); s=sub.add_parser('silos');s.add_argument('csv',nargs='?');s.add_argument('--coluna',action='append',default=[]);sub.add_parser('portal-conab')
    a=p.parse_args()
    try:
        if a.cmd=='pocos':acquire_wells(ROOT,a.somente_basico)
        elif a.cmd=='portal-conab':webbrowser.open(CONAB)
        else:
            path=a.csv
            if not path:
                from tkinter import Tk,filedialog
                tk=Tk();tk.withdraw();path=filedialog.askopenfilename(title='Selecione o CSV público CONAB/SICARM',filetypes=[('CSV','*.csv'),('Todos','*.*')]);tk.destroy()
            if not path:return
            import_storage(ROOT,path,dict(x.split('=',1) for x in a.coluna))
    except Exception as exc:
        print('ERRO:',exc,file=sys.stderr);sys.exit(1)
if __name__=='__main__':main()
