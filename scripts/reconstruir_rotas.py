import json, math, pathlib, collections
from shapely.geometry import shape
from shapely.ops import unary_union
from scipy.spatial import cKDTree
import networkx as nx
p=pathlib.Path(__file__).resolve().parents[1]; d=p/'data'; load=lambda n:json.loads((d/n).read_text())
orig=json.loads((p/'docs'/'rotas_esquematicas_origem.geojson').read_text()); lines=[]
for n in ['rodovias_federais','rodovias_estaduais','estradas_vicinais']:
 for f in load(n+'.geojson')['features']:
  g=shape(f['geometry']);lines.extend(g.geoms if g.geom_type=='MultiLineString' else [g])
net=unary_union(lines); G=nx.Graph(); K=math.cos(math.radians(20.5)); xy=lambda a:(a[0]*K*111.195,a[1]*111.195)
for l in net.geoms:
 if l.geom_type!='LineString':continue
 c=list(l.coords)
 for a,b in zip(c,c[1:]):
  if a!=b:G.add_edge(a,b,weight=math.dist(xy(a),xy(b)))
comp=sorted(nx.connected_components(G),key=len,reverse=True); print('nodes',len(G),'components',len(comp),'biggest',len(comp[0]),flush=True)
# Only connected main network; no synthetic connecting lines. Nodes within 3 km of study waypoint.
G=G.subgraph(comp[0]); nodes=list(G); tree=cKDTree([xy(v) for v in nodes]); results=[]; pending=[]; report=[]
for f in orig['features']:
 props=f['properties']; name=props['nome']; fid=props['id']
 if fid=='ROTA-INST-001':results.append(f);report.append({'id':fid,'name':name,'status':'referência preservada','date':props['data_corte']});continue
 g=f['geometry']; seqs=[g['coordinates']] if g['type']=='LineString' else g['coordinates'][:2] if fid=='ROTA-EST-032' else []
 paths=[]; offsets=[]; fail=''; length=0
 for seq in seqs:
  ds,ids=tree.query([xy(a) for a in seq]); offsets.extend(map(float,ds));
  if max(ds)>3:fail='Sede/ponto de referência a mais de 3 km da rede conectada';break
  path=[]
  for a,b in zip(ids,ids[1:]):
   aa,bb=nodes[a],nodes[b]; q=nx.astar_path(G,aa,bb,heuristic=lambda a,b:math.dist(xy(a),xy(b)),weight='weight'); length+=sum(G[u][v]['weight'] for u,v in zip(q,q[1:]));path.extend(q if not path else q[1:])
  if len(path)<2:fail='Sem segmento rodoviário distinto';break
  paths.append(path)
 if not paths or fail:
  pending.append({'id':fid,'name':name,'reason':fail or 'Sem eixo terrestre definido'}); print('PENDING',name,fail,flush=True); continue
 new=dict(props); new.update(geometria_natureza='Traçado terrestre de estudo calculado sobre a rede viária local; não validado para navegação',metodo_geometria='Caminho de menor distância sobre segmentos existentes de rodovias federais, estaduais e estradas vicinais; conexão em interseções geométricas, sem verificação de acessos, sentidos ou desníveis. Pontos de referência ajustados à rede, sem conectores retos. Não reproduz itinerário histórico ou oficial.',validacao_necessaria='Verificar continuidade real, cruzamentos em desnível, acesso autorizado, condições da via e itinerário oficial em campo.',data_calculo_rodoviario='2026-11-28',distancia_aprox_km=round(length,1),ajuste_maximo_ponto_km=round(max(offsets),3),fonte_rede_viaria='PIN MS/SEMADESC — cópia histórica local do pacote 14/09/2026')
 if fid=='ROTA-EST-032':new['metodo_geometria']+=' Somente os dois eixos terrestres; alternativas hídricas excluídas.'
 geom={'type':'LineString','coordinates':paths[0]} if len(paths)==1 else {'type':'MultiLineString','coordinates':paths}; allpts=[v for a in paths for v in a]; bb=[min(v[0] for v in allpts),min(v[1] for v in allpts),max(v[0] for v in allpts),max(v[1] for v in allpts)]
 results.append({'type':'Feature','id':f['id'],'properties':new,'geometry':geom,'bbox':bb}); report.append({'id':fid,'name':name,'status':'calculada; não validada','km':round(length,1),'max_snap_km':round(max(offsets),3)}); print('OK',name,round(length),round(max(offsets),2),flush=True)
(p/'docs'/'rotas_esquematicas_origem.geojson').write_text(json.dumps(orig,ensure_ascii=False,separators=(',',':')));(d/'rotas_culturais_propostas.geojson').write_text(json.dumps({'type':'FeatureCollection','features':results},ensure_ascii=False,separators=(',',':')));(d/'rotas_pendentes.json').write_text(json.dumps(pending,ensure_ascii=False));(p/'docs'/'auditoria_rotas_v060.json').write_text(json.dumps({'network_nodes':len(G),'routes':report,'pending':pending},ensure_ascii=False,indent=2));print('TOTAL',len(results),len(pending))
