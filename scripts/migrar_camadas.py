import zipfile,json,csv,io,pathlib,hashlib,collections
from shapely.geometry import shape,mapping
from shapely import make_valid
import sys
if len(sys.argv)!=2: raise SystemExit('Uso: python '+sys.argv[0]+' caminho/atlas-interativo-ms-main.zip')
ZIP_PATH=pathlib.Path(sys.argv[1]); Z=zipfile.ZipFile(ZIP_PATH); R='atlas-interativo-ms-main/'; O=pathlib.Path(__file__).resolve().parent.parent
rows={r['id']:r for r in csv.DictReader(io.StringIO(Z.read(R+'atlas_ms_v1.8.0-dev_catalogo_camadas.csv').decode('utf-8-sig')))}
# Select only documented local datasets; preserve original snapshot in user's ZIP.
S='''municipios_limites|Território|Limites municipais|#81908a|MUNICIPIO GEOCODIGO AREA_KM2
municipios_sedes|Território|Sedes municipais|#34463d|nome_oficial codigo_ibge populacao_2025
localidades_aglomerados|Território|Aglomerados rurais e urbanos|#b38450|NOME TIPO ZONA MUNICIPIO
localidades_ibge_completas|Território|Localidades IBGE 2022|#826f55|NM_LOCALID NM_MUN CT_LOCALID SCT_LOCALI CD_LOCALID
assentamentos_rurais_incra|Comunidades|Assentamentos rurais|#b77c3c|cd_sipra nome_proje municipio area_hecta capacidade num_famili fase data_de_cr
terras_indigenas_poligonos|Comunidades|Terras indígenas|#936638|terrai_cod terrai_nom etnia_nome municipio_ superficie fase_ti modalidade data_atual
territorios_quilombolas_poligonos|Comunidades|Territórios quilombolas|#ad783d|cd_quilomb nm_comunid nm_municip nr_familia st_titulad fase dt_sync
localidades_indigenas_ibge|Comunidades|Localidades indígenas|#a15c34|NM_LI NM_MUNIC SITUACAO NM_TI FASE
localidades_quilombolas_ibge|Comunidades|Localidades quilombolas|#8e573d|NM_CQ NM_MUNIC NM_TQ OCORRENCIA
isa_uc_ms|Ambiente|Unidades de conservação — mosaico MS|#2f7947|NOME_UC MUNICIPIO CATEGORIA GRUPO_DESC ESFERA DOMINIO
isa_za_ms|Ambiente|Zonas de amortecimento|#72a14f|NOME_UC Field
isa_corredores_ecologicos|Ambiente|Corredores ecológicos|#61965d|corredor
isa_uso_restrito|Ambiente|Áreas de uso restrito — MS|#ca9c3e|CLASSE TOPONIMIA
isa_aur_pantanal|Ambiente|Área de uso restrito — Pantanal|#ac8e42|id hectares
mapa_zee_ms|Ambiente|Zoneamento ecológico-econômico|#8e9a58|zonas sigla area_km2
mapa_solos_ms|Ambiente|Solos — 1:250.000|#b88b52|classe classe_pri hectares sourcethm
rodovias_federais|Logística|Rodovias federais|#c26d34|NOME JURD COBE TIPO EXTENSAO_Km
rodovias_estaduais|Logística|Rodovias estaduais|#d49a45|NOME JURD COBE TIPO EXTENSAO_Km
estradas_vicinais|Logística|Estradas vicinais|#b6a280|NOME JURD COBE TIPO dist_km
ferrovias_operacao|Logística|Ferrovias concedidas|#60597c|vhr_ferrov vhr_nomeli nome_patioinicial nome_patiofinal uf
terminais_ferroviarios|Logística|Terminais ferroviários|#57496c|terminal_ mercadoria_ capacidade_tu_dia ano_ uf ferrovia_
instalacoes_portuarias|Logística|Instalações portuárias|#456b85|nome tipo municipio hidrovia
hidrovia_paraguai_ven_antaq|Logística|Vias navegadas — ANTAQ|#548bab|nome nome_rio navegacao tipo extensao
escolas|Serviços|Escolas — Censo 2025|#746d9b|CO_ENTIDADE NO_ENTIDADE NO_MUNICIPIO TP_LOCALIZACAO TP_DEPENDENCIA TP_SITUACAO_FUNCIONAMENTO
pib_municipal_2021|Economia|PIB municipal 2023|#468375|municipio codigo_ibge valor unidade periodo pib_mil_reais pib_reais
pib_per_capita_2021|Economia|PIB per capita 2023|#518b8a|municipio codigo_ibge valor unidade periodo
populacao_censo_2022_ms|Economia|População municipal 2022|#799f65|municipio codigo_ibge valor unidade periodo
rotas_culturais_propostas|Itinerários|Rotas e itinerários de estudo|#a76a27|id nome eixo tipo_registro status_institucional situacao descricao data_corte geometria_natureza metodo_geometria validacao_necessaria fonte fonte_url municipios
mapa_qualidade_agua_ana|Água|Estações de qualidade da água|#307da2|NOME TIPOESTACAO CODIGO OPERANDO BACIANOME SUBBACIANOME ULTIMAATUALIZACAO'''
notes={'municipios_sedes':'Pontos das sedes; não representam áreas urbanizadas. População estimada 2025.','localidades_aglomerados':'Não equivale à totalidade das áreas urbanizadas.','localidades_ibge_completas':'Localidades pontuais, não perímetros.','localidades_indigenas_ibge':'Localidades censitárias públicas, não limites de terras indígenas.','localidades_quilombolas_ibge':'Localidades censitárias públicas, não limites de territórios.','terras_indigenas_poligonos':'Preservar fase administrativa.','territorios_quilombolas_poligonos':'Preservar situação administrativa.','isa_uc_ms':'Mosaico estadual; não constitui garantia de inventário completo.','isa_uso_restrito':'Base estadual, não camada declaratória do CAR.','isa_aur_pantanal':'Base estadual, não camada declaratória do CAR.','mapa_solos_ms':'Escala regional 1:250.000; não indica aptidão individual. Cor de referência não é simbologia pedológica oficial.','escolas':'Cobertura posicional documentada de 89,6%; não representa todas as escolas.','rotas_culturais_propostas':'32 propostas de estudo e Rota Bioceânica institucional. Traçados esquemáticos não são navegação nem autorizam acesso.','pib_municipal_2021':'Indicador municipal, não desagregar por hexágono.','pib_per_capita_2021':'Valor reproduzido; escala municipal.','populacao_censo_2022_ms':'Indicador municipal, não desagregar por hexágono.','mapa_qualidade_agua_ana':'Localização de estações; não representa resultados de qualidade.'}
def load(path):
 s=Z.read(R+path).decode('utf-8-sig');return json.JSONDecoder().raw_decode(s[s.index('={"type"')+1:] if path.endswith('.js') else s)[0]
def write(path,d): (O/path).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
def rd(a): return [rd(b) for b in a] if isinstance(a,(tuple,list)) else round(a,6) if isinstance(a,float) else a
def convert(f,fields,i):
 g=shape(f['geometry']);g=g if g.is_valid else make_valid(g)
 if g.is_empty or g.geom_type=='GeometryCollection':return None
 g=g.simplify(0.00018,preserve_topology=True) if g.geom_type not in ('Point','MultiPoint') else g
 m=mapping(g);m['coordinates']=rd(m['coordinates']);p=f.get('properties',{})
 return {'type':'Feature','id':str(i),'properties':{k:p[k] for k in fields if k in p},'geometry':m,'bbox':rd(g.bounds)}
meta=[];report=[]
for l in ('hex|Território|Malha territorial — 250 km²|#829c87|hex_id area_nominal_km2 area_efetiva_ms_km2 celula_borda_estadual\n'+S).splitlines():
 id,group,name,color,fields=l.split('|'); row=rows.get(id,{})
 path=row.get('snapshot_arquivo') or 'dados/precalculados/malha_territorial_250km2.geojson';raw=load(path);fs=[];skipped=0
 for i,f in enumerate(raw['features']):
  try:
   x=convert(f,fields.split(),f.get('properties',{}).get('hex_id',i) if id=='hex' else i)
   if x:fs.append(x)
   else:skipped+=1
  except Exception:skipped+=1
 file=f'data/{id}.geojson';write(file,{'type':'FeatureCollection','features':fs})
 url=row.get('sourcePage') or row.get('downloadUrl') or row.get('url') or ('https://github.com/cbuson/atlas-interativo-ms' if id=='rotas_culturais_propostas' else 'https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html')
 src=row.get('source','IBGE — Malha Municipal Digital 2025; grade derivada do atlas de referência').replace('JOAJU MS','atlas de referência')
 date=row.get('captureDate') or ('2026-09-14' if '2026_09_14' in path else '2026-08-10' if '2026_08_10' in path or id=='hex' else 'pacote de 14/09/2026')
 meta.append(dict(id=id,group=group,name=name,color=color,count=len(fs),source=src,url=url,date=date,file=file,default=id in ('hex','municipios_limites','municipios_sedes'),note=notes.get(id,'Cópia histórica do pacote de origem; cobertura e atualização não verificadas nesta versão.'),license=row.get('license') or 'Condições da fonte original; verificar antes da publicação externa.'))
 report.append(dict(id=id,original_path=path,original_count=len(raw['features']),display_count=len(fs),skipped=skipped,original_status=row.get('dataStatus'),source=src,source_url=url))
 print(id,len(fs),skipped,flush=True)
write('data/catalog.json',meta);write('docs/inventario_migracao.json',report)
for f in ['LICENSE-CODE-MIT.txt','LICENSE-CONTENT-CC-BY-4.0.txt']:(O/'docs'/f).write_bytes(Z.read(R+f))
(O/'docs'/'origem.txt').write_text('Base de dados e referência de interface: JOAJU MS v1.8.0-dev, build 14/09/2026.\nhttps://github.com/cbuson/atlas-interativo-ms\nSHA-256 ZIP original: '+hashlib.file_digest(open(ZIP_PATH,'rb'),'sha256').hexdigest()+'\n',encoding='utf-8')
print('total',len(meta),sum(m['count'] for m in meta))
