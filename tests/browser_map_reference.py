"""Optional Playwright DOM test. WFS and IndexedDB simulated, no real requests. Requires Chromium and playwright."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import re,json,base64
root=Path(__file__).resolve().parents[1]
html=re.sub(r'<script[^>]+></script>','',re.sub(r'<link[^>]+>','',(root/'index.html').read_text()))
files={n:json.loads((root/'data'/n).read_text()) for n in ['catalog.json','hex-stats.json','online-sources.json','sicar-online-themes.json','municipios_limites.geojson','municipios_sedes.geojson','mapa_solos_ms.geojson','mapa_hidrogeologico_ms.geojson','bacias_hidrograficas_sgb_2024.geojson']}
for k,v in files.items():
 if k.endswith('.geojson') and k not in ('municipios_limites.geojson','municipios_sedes.geojson'):
  v['features']=[f for f in v['features'] if f.get('bbox') and f['bbox'][0]<=-54.48 and f['bbox'][2]>=-54.68 and f['bbox'][1]<=-20.34 and f['bbox'][3]>=-20.54]
html=html.replace('src="assets/icon.svg"','src="data:image/svg+xml;base64,'+base64.b64encode((root/'assets/icon.svg').read_bytes()).decode()+'"')
print('fixtures ready',flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1280,'height':900},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(html);page.add_style_tag(content=(root/'style.css').read_text());
 page.evaluate('''files=>{window.fetch=async u=>{let k=String(u).split('/').pop().split('?')[0];return {ok:k in files,status:k in files?200:404,json:async()=>files[k]}};const dbs=new Map();Object.defineProperty(window,'indexedDB',{value:{open(name){const r={};setTimeout(()=>{let stores=dbs.get(name),fresh=!stores;if(fresh){stores=new Map();dbs.set(name,stores)}r.result={createObjectStore(n){stores.set(n,new Map())},close(){},transaction(n){const t={};let s=stores.get(n);let req=v=>{let a={result:structuredClone(v)};clearTimeout(t.timer);t.timer=setTimeout(()=>t.oncomplete?.(),0);return a};t.objectStore=()=>({getAll:()=>req([...s.values()]),get:k=>req(s.get(k)),put:(v,k)=>{s.set(k??v.id,structuredClone(v));return req(k??v.id)},add:(v,k)=>{s.set(k??v.id,structuredClone(v));return req(k??v.id)},delete:k=>{s.delete(k);return req(undefined)}});return t}};if(fresh)r.onupgradeneeded?.();r.onsuccess?.()},0);return r}}});let cb;let point={coords:{latitude:-20.444722,longitude:-54.581666,accuracy:5,altitude:530,heading:null,speed:null},timestamp:Date.now()};Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition(ok){setTimeout(()=>ok(point),10)},watchPosition(ok){cb=ok;setTimeout(()=>ok(point),10);return 1},clearWatch(){cb=null}}});window.testNext=()=>{point={coords:{...point.coords,longitude:-54.582666},timestamp:point.timestamp+6000};cb?.(point)};}''',files)
 for name in ['acquisition.js','app.js','map-reference.js','help.js','field-core.js','field-territory.js','field-area.js','field.js','federal.js','online.js','sicar-local.js','sicar-selective.js']:
  page.add_script_tag(content=(root/name).read_text())
 try:
  page.wait_for_function("data.has('municipios_limites')",timeout=15000)
  page.evaluate("""()=>{window.tileRequests=[];const Orig=window.Image;window.Image=function(){const img=new Orig();const desc=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(img,'src',{set(v){if(String(v).startsWith('https://tile.openstreetmap.org/')){tileRequests.push(v);const ca=document.createElement('canvas');ca.width=ca.height=256;const g=ca.getContext('2d');g.fillStyle='#e9e3cb';g.fillRect(0,0,256,256);g.strokeStyle='#b0936d';g.lineWidth=8;g.beginPath();g.moveTo(0,20);g.lineTo(256,230);g.stroke();desc.set.call(this,ca.toDataURL());}else desc.set.call(this,v)},get(){return desc.get.call(this)}});return img}}""")
  assert page.evaluate("!enabled.has('hex')")
  assert page.locator('#coords').inner_text().startswith('Centro:')
  assert page.evaluate('tileRequests.length')==0
  page.locator('#reference').click();page.locator('[name=ivy-base][value=osm]').check();page.wait_for_function('document.querySelector("#osm-state").textContent.includes("online")',timeout=10000)
  assert 0<page.evaluate('tileRequests.length')<=36
  assert page.locator('#osm-attribution').is_visible()
  page.locator('#reference-close').click();page.wait_for_timeout(800);page.screenshot(path='/tmp/ivy057_reference_desktop.png');page.locator('#reference').click();page.locator('[name=ivy-base][value=osm-gray]').check();page.wait_for_function('document.querySelector("#osm-state").textContent.includes("online")');assert page.evaluate("!enabled.has('hex')")
  page.locator('#reference-grid').uncheck();page.locator('#reference-close').click();page.set_viewport_size({'width':390,'height':844});page.locator('#reference').click();assert page.locator('#panelbody').evaluate('(e)=>e.scrollWidth<=e.clientWidth+2');page.locator('#reference-grid').check();page.screenshot(path='/tmp/ivy057_reference_mobile.png');page.locator('[name=ivy-base][value=local]').check();page.locator('#reference-close').click();assert not page.locator('#osm-attribution').is_visible();assert page.evaluate('document.querySelector("#osm-map").hidden');assert not errors,errors;print('DOM: default local, 3 base options, visible tile requests, attribution, grid toggle, mobile OK')
 finally:b.close()
