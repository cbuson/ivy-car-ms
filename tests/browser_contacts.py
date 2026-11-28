"""Render the real bundled contacts; all HTTP data mocked from local files."""
from pathlib import Path
import re,json,base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=re.sub(r'<script[^>]+></script>','',re.sub(r'<link[^>]+>','',(root/'index.html').read_text()))
html=html.replace('src="assets/icon.svg"','src="data:image/svg+xml;base64,'+base64.b64encode((root/'assets/icon.svg').read_bytes()).decode()+'"')
names=['catalog.json','hex-stats.json','municipios_limites.geojson','municipios_sedes.geojson','hidrogeologia_contatos_sgb_2024.geojson','mapa_hidrogeologico_ms.geojson','rotas_culturais_propostas.geojson','rotas_pendentes.json']
files={n:json.loads((root/'data'/n).read_text()) for n in names}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_style_tag(content=(root/'style.css').read_text());page.evaluate('''files=>{window.fetch=async u=>{let k=String(u).split('/').pop().split('?')[0];return {ok:k in files,status:k in files?200:404,json:async()=>files[k]}}}''',files)
 for name in ['acquisition.js','app.js','map-reference.js','help.js','field-core.js','field-territory.js','field-area.js','field.js','federal.js','online.js','sicar-local.js','sicar-selective.js']:
  page.add_script_tag(content=(root/name).read_text())
 try:
  page.wait_for_function("data.has('municipios_limites')&&data.has('municipios_sedes')",timeout=15000)
  page.evaluate("async()=>{await toggle(CONTACTS,true);legend();camera.x=-55.9541;camera.y=-21.1073;camera.scale=142;requestDraw();$('notice').hidden=true;}")
  page.wait_for_timeout(500)
  assert page.evaluate("data.get(CONTACTS).features.length")==1123
  assert page.locator('.linekey').count()==2
  assert page.locator('.linekey').nth(1).get_attribute('style').find('dashed')>=0
  assert page.evaluate("contactStyle('aflorante',100).width<contactStyle('aflorante',1300).width")
  assert page.evaluate("contactStyle('interpretado',1300).dash.length===2")
  page.screenshot(path='/mnt/data/IVY_CAR_v0.6.0_contactos.png')
  page.evaluate("async()=>{await toggle('mapa_hidrogeologico_ms',true);legend();$('notice').hidden=true;}");page.wait_for_timeout(500);page.screenshot(path='/mnt/data/IVY_CAR_v0.6.0_hidrogeologia.png')
  page.evaluate("async()=>{await renderRoutes();}")
  assert page.locator('#route-choice option').count()==33
  page.select_option('#route-choice','0');assert page.evaluate("data.get('rotas_culturais_propostas').features.length")==1
  assert page.evaluate("data.get('rotas_culturais_propostas').features[0].properties.id")=='ROTA-INST-001'
  page.select_option('#route-choice','1');assert page.evaluate("data.get('rotas_culturais_propostas').features.length")==1
  assert page.evaluate("data.get('rotas_culturais_propostas').features[0].properties.id")!='ROTA-INST-001'
  page.screenshot(path='/mnt/data/IVY_CAR_v0.6.0_rotas.png')
  page.click('#route-hide');assert not page.evaluate("enabled.has('rotas_culturais_propostas')")
  page.evaluate("IvyHelp.show('atualizacao')");assert 'Datas de corte' in page.locator('#paneltitle').inner_text() if page.locator('#paneltitle').count() else 'Datas de corte' in page.locator('#panelbody').inner_text() or page.locator('#ivy-help-nav').count()==1
  page.set_viewport_size({'width':390,'height':844});page.evaluate('fitMS()');page.wait_for_timeout(400);assert page.locator('#panelbody').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2');assert not errors,errors
  print('Browser: 1123 real contacts, matching solid/dashed legend, zoom styling, hydrostratigraphy overlay, mobile panel, no JS errors')
 finally:b.close()
