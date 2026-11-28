"""Atualiza as classes de solos/RADAM a partir do renderer ArcGIS oficial.
Não substitui a geometria nem altera o catálogo se o serviço falhar.
"""
import json, pathlib, urllib.request, sys, tempfile, re
ROOT=pathlib.Path(__file__).resolve().parent.parent
TARGETS={'mapa_solos_ms':'https://www.pinms.ms.gov.br/arcgis/rest/services/IMASUL/SiriemaGeo_Sisla/MapServer/42?f=json','mapa_vegetacao_original_radam':'https://www.pinms.ms.gov.br/arcgis/rest/services/SGI/Vegetacao_RADAM_MS/MapServer/0?f=json'}
def parse_renderer(r,features):
    if r.get('type')!='uniqueValue':raise ValueError('Renderer não é categórico.')
    field=r.get('field1') or r.get('fields',[None])[0]
    if not field or r.get('field2') or r.get('field3') or len(r.get('fields',[]))>1:raise ValueError('Campo de classificação múltiplo ou desconhecido.')
    if not all(field in f['properties'] for f in features):raise ValueError(f'Campo {field} não disponível em todas as feições.')
    classes={}
    def add(value,label,symbol):
        c=symbol.get('color');style=symbol.get('style')
        if not isinstance(c,list) or len(c)<3 or not all(isinstance(x,int) and 0<=x<=255 for x in c[:3]) or style not in ('esriSFSSolid',None):return
        classes[str(value)]={'value':str(value),'label':str(label or value),'color':'#%02x%02x%02x'%tuple(c[:3]),'provisional':False}
    for x in r.get('uniqueValueInfos',[]):add(x.get('value'),x.get('label'),x.get('symbol',{}))
    for g in r.get('uniqueValueGroups',[]):
        for x in g.get('classes',[]):
            for v in x.get('values',[]):
                if isinstance(v,list) and len(v)==1:add(v[0],x.get('label'),x.get('symbol',{}))
    vals={str(f['properties'][field]) for f in features}; missing=vals-set(classes)
    if missing:raise ValueError(f'{len(missing)} classes sem símbolo oficial compatível. Catálogo anterior preservado. Exemplos: {sorted(missing)[:5]}')
    return field,[classes[k] for k in sorted(vals)]
def main():
    f=ROOT/'data/catalog.json';cat=json.loads(f.read_text(encoding='utf-8')); ok=0
    for m in cat:
        if m['id'] not in TARGETS:continue
        try:
            u=TARGETS[m['id']];req=urllib.request.Request(u,headers={'User-Agent':'IVY-CAR/0.4.5'});
            with urllib.request.urlopen(req,timeout=45) as response: raw=response.read(20_000_001)
            if len(raw)>20_000_000:raise ValueError('Resposta excessiva')
            obj=json.loads(raw); fs=json.loads((ROOT/m['file']).read_text(encoding='utf-8'))['features'];field,cls=parse_renderer(obj['drawingInfo']['renderer'],fs)
            m['symbology']={'field':field,'title':'Classes oficiais — '+field,'classes':cls,'note':'Cores de preenchimento obtidas do renderer oficial PIN MS; contornos e opacidade adaptados à visualização web.','source':u,'fillOpacity':1}; ok+=1;print('OK',m['name'],len(cls),'classes')
        except Exception as e:print('PENDENTE',m['name'],str(e))
    if ok:
        tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(cat,ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(f)
    print('Atualize o navegador com Ctrl+F5. Camadas não atualizadas permanecem com legenda provisória identificada.')
    return 0 if ok==len(TARGETS) else 1
if __name__=='__main__':sys.exit(main())
