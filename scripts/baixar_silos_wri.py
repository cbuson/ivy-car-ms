"""Download verificável de armazéns CONAB/WRI; guarda exclusivamente MS."""
import argparse, io, math, json, subprocess, sys, urllib.request, hashlib
from pathlib import Path
from adquirir_agua_logistica import ROOT, RAW, boundaries, municipality, feature, save_layer
URL='https://data.source.coop/tristangruppwri/soft-commodity-infrastructure/facilities/BR_intake_points.parquet'
CATALOG='https://source.coop/tristangruppwri/soft-commodity-infrastructure'
SHA256='d8eb5305b6f830766b6b366ad03698434542d0a1b403a2cb0e95808059cfc4c3'
SIZE=1355041
FIELDS=['cda','especie','tipo','tipo_entidade','municipio_nome','cod_ibge','uf','capacity_t','cap_exp_t','cap_rec_t','lat','lon','basis','geom_method']

def verify(raw):
    if len(raw)!=SIZE or hashlib.sha256(raw).hexdigest()!=SHA256:
        raise ValueError('O tamanho ou SHA-256 não corresponde à edição WRI documentada. Nenhuma camada foi alterada.')
    if raw[:4]!=b'PAR1' or raw[-4:]!=b'PAR1':raise ValueError('Arquivo não é Parquet.')

def fetch():
    print('Baixando a edição documentada (1,29 MiB)...',flush=True)
    with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'IVY-CAR/0.4.9'}),timeout=45) as response:
        raw=response.read(SIZE+1)
    verify(raw);return raw

def read_rows(raw,install=False):
    try:import pyarrow.parquet as pq
    except ImportError:
        folder=ROOT.parent/'IVY-CAR-DADOS'/'dependencias'/f'pyarrow-py{sys.version_info.major}{sys.version_info.minor}'
        sys.path.insert(0,str(folder))
        try:import pyarrow.parquet as pq
        except ImportError:
            if not install:raise RuntimeError('PyArrow não instalado. Execute com --instalar-dependencias para autorizar instalação local.')
            print('Instalando leitor Parquet e dependências em pasta externa ao Git...',flush=True)
            subprocess.run([sys.executable,'-m','pip','install','--only-binary=:all:','--target',str(folder),'pyarrow>=17,<25'],check=True,timeout=300)
            import importlib;importlib.invalidate_caches()
            import pyarrow.parquet as pq
    tab=pq.read_table(io.BytesIO(raw),columns=FIELDS)
    if tab.num_rows!=18802:raise ValueError('Quantidade de linhas diferente da edição publicada.')
    return tab.to_pylist()

def nonnegative(value):
    if value is None:return None
    try:n=float(value)
    except (TypeError,ValueError):return None
    return n if math.isfinite(n) and n>=0 else None

def transform(rows,bounds):
    fs=[]; rejects=[]; seen=set(); ms=0
    for i,r in enumerate(rows,1):
        if str(r.get('uf','')).strip().upper()!='MS':continue
        ms+=1
        x,y=r.get('lon'),r.get('lat');id=str(r.get('cda') or '').strip()
        try:x,y=float(x),float(y)
        except (TypeError,ValueError):x=y=None
        m=municipality(x,y,bounds)
        if not id or not m or r.get('basis')!='observed' or r.get('geom_method')!='registered':
            rejects.append({'linha':i,'motivo':'CDA, localização ou origem de coordenada inválida'});continue
        props={'codigo_cda':id,'municipio_declarado':r.get('municipio_nome'),'municipio_cartografico':m,'codigo_ibge':r.get('cod_ibge'),'latitude':y,'longitude':x,'tipo_armazenagem':r.get('tipo'),'especie':r.get('especie'),'tipo_entidade':r.get('tipo_entidade'),'capacidade_t':nonnegative(r.get('capacity_t')),'capacidade_expedicao_t_dia':nonnegative(r.get('cap_exp_t')),'capacidade_recebimento_t_dia':nonnegative(r.get('cap_rec_t')),'fonte':'CONAB/SICARM — compilação WRI, 2026','metodo_coordenada':'registrada na fonte','data_compilacao':'2026-07-23'}
        key=json.dumps(props,sort_keys=True,ensure_ascii=False,allow_nan=False)
        if key in seen:rejects.append({'linha':i,'motivo':'duplicata idêntica'});continue
        seen.add(key);fs.append(feature(f'{id}-{i}',x,y,props))
    if not fs:raise ValueError('Nenhum registro válido de MS; camada anterior preservada.')
    return fs,rejects,ms

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--arquivo',type=Path);parser.add_argument('--instalar-dependencias',action='store_true');a=parser.parse_args()
    try:
        raw=a.arquivo.read_bytes() if a.arquivo else fetch();verify(raw)
        rows=read_rows(raw,a.instalar_dependencias);fs,rej,n=transform(rows,boundaries(ROOT))
        meta={'id':'armazens_sicarm_ms','group':'Logística','name':'Silos e armazéns — CONAB/WRI (2026)','color':'#d17b23','source':'World Resources Institute, Soft Commodity Infrastructure (Brazil); origem CONAB/SICARM','url':CATALOG,'date':'Compilação 23/07/2026; arquivo modificado 20/08/2026','license':'CC BY 4.0 declarada pelo catálogo WRI; preservar crédito e verificar condições da fonte original CONAB antes da publicação.','note':f'{n} linhas com UF MS; {len(rej)} descartadas. Limites municipais simplificados do protótipo. Não representa estoque atual nem atualização em tempo real. CDA repetidos não idênticos mantidos; não somar capacidades sem auditoria.'}
        save_layer(ROOT,meta,fs,{'fonte':URL,'sha256_arquivo':SHA256,'registros_origem_brasil':len(rows),'registros_uf_ms':n,'excluidos_ms':rej,'transformacoes':'filtro UF MS, controle ponto-polígono, seleção de atributos, sem nomes/endereço, remoção de duplicatas idênticas'})
    except Exception as exc:print('ERRO:',exc,file=sys.stderr);sys.exit(1)
if __name__=='__main__':main()
