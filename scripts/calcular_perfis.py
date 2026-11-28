import zipfile,json,pathlib
from shapely.geometry import shape
from shapely import make_valid, union_all
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
import sys
if len(sys.argv)!=2: raise SystemExit('Uso: python '+sys.argv[0]+' caminho/atlas-interativo-ms-main.zip')
ZIP_PATH=pathlib.Path(sys.argv[1]); Z=zipfile.ZipFile(ZIP_PATH); R='atlas-interativo-ms-main/'; O=pathlib.Path(__file__).resolve().parent.parent; report=json.loads((O/'docs/inventario_migracao.json').read_text()); paths={x['id']:x['original_path'] for x in report}
proj=Transformer.from_crs('EPSG:4326','+proj=laea +lat_0=-20.5 +lon_0=-54.5 +datum=WGS84 +units=m +no_defs',always_xy=True).transform
def load(id):
 p=paths[id];s=Z.read(R+p).decode('utf-8-sig');return json.JSONDecoder().raw_decode(s[s.index('={"type"')+1:] if p.endswith('.js') else s)[0]['features']
def geo(f):
 g=transform(proj,shape(f['geometry']));return g if g.is_valid else make_valid(g)
grid=load('hex'); gg=[geo(f) for f in grid]; stats=[dict(hex_id=f['properties']['hex_id'],area_km2=round(g.area/1e6,4)) for f,g in zip(grid,gg)];gt=STRtree(gg)
for id,key in [('assentamentos_rurais_incra','assentamentos'),('terras_indigenas_poligonos','terras_indigenas'),('territorios_quilombolas_poligonos','quilombolas'),('isa_uc_ms','unidades_conservacao')]:
 geos=[geo(f) for f in load(id)];tr=STRtree(geos)
 for i,g in enumerate(gg):
  cuts=[g.intersection(geos[j]) for j in tr.query(g,predicate='intersects')];cuts=[c for c in cuts if c.area>0];area=union_all(cuts).area if cuts else 0
  stats[i][key+'_km2']=round(area/1e6,4);stats[i][key+'_pct']=round(100*area/g.area,3) if g.area else None;stats[i][key+'_n']=len(cuts)
 print(id,'done',flush=True)
for id,key in [('municipios_sedes','sedes'),('escolas','escolas'),('localidades_ibge_completas','localidades')]:
 for s in stats:s[key+'_n']=0
 for f in load(id):
  g=geo(f);hits=gt.query(g,predicate='intersects')
  if len(hits):stats[min(hits,key=lambda i:stats[i]['hex_id'])][key+'_n']+=1
 print(id,'done',flush=True)
for id,key in [('rodovias_federais','rodovias_federais_km'),('rodovias_estaduais','rodovias_estaduais_km')]:
 geos=[geo(f) for f in load(id)];tr=STRtree(geos)
 for i,g in enumerate(gg):
  cuts=[g.intersection(geos[j]) for j in tr.query(g,predicate='intersects')];stats[i][key]=round(union_all(cuts).length/1000,3) if cuts else 0
 print(id,'done',flush=True)
(O/'data/hex-stats.json').write_text(json.dumps({x['hex_id']:x for x in stats},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('total area',sum(x['area_km2'] for x in stats),'schools',sum(x['escolas_n'] for x in stats))
