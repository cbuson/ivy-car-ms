"""Optional browser test of teaching help with local fixtures, no remote CAR requests."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import re,json,base64
root=Path(__file__).resolve().parents[1]
html=re.sub(r'<script[^>]+></script>','',re.sub(r'<link[^>]+>','',(root/'index.html').read_text()))
files={n:json.loads((root/'data'/n).read_text()) for n in ['catalog.json','hex-stats.json','online-sources.json','sicar-online-themes.json','municipios_limites.geojson','municipios_sedes.geojson']}
html=html.replace('src="assets/icon-192.png"','src="data:image/png;base64,'+base64.b64encode((root/'assets/icon-192.png').read_bytes()).decode()+'"')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html);page.add_style_tag(content=(root/'style.css').read_text());page.evaluate('files=>{window.fetch=async u=>{let k=String(u).split("/").pop().split("?")[0];return {ok:k in files,status:k in files?200:404,json:async()=>files[k]}}}',files)
 for name in re.findall(r'<script src="([^"?]+)',(root/'index.html').read_text()):page.add_script_tag(content=(root/name).read_text())
 page.wait_for_function("data.has('municipios_limites')",timeout=15000)
 page.locator('#help').click();page.locator('#ivy-help-nav').select_option('guia');assert page.locator('#learn-count').inner_text()=='113 de 113 fichas';page.locator('#learn-search').fill('poços cadastrados');assert page.locator('#learn-count').inner_text()=='1 de 113 fichas';assert 'Atividade para o estudante' in page.locator('#learn-results').inner_text();assert page.locator('#panelbody').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2');page.locator('#ivy-help-nav').select_option('aulas');assert page.locator('#learning-lessons article').count()==7
 page.locator('#ivy-help-nav').select_option('arquitetura');assert page.locator('.ivy-arch-node').count()==3;assert 'não implica custo zero' in page.locator('#panelbody').inner_text().lower();assert page.locator('#panelbody').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2');page.locator('#ivy-help-nav').select_option('offline');assert 'Android' in page.locator('#panelbody').inner_text();assert 'iPhone/iPad' in page.locator('#panelbody').inner_text();page.evaluate("showLayerInfo('pocos_siagas_ms')");assert 'O que permite fazer' in page.locator('#panelbody').inner_text();assert 'Atividade para o estudante' in page.locator('#panelbody').inner_text();assert not errors,errors;print('Mobile: architecture, installation, guide, 7 lessons and layer information OK');b.close()
