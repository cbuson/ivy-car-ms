'use strict';
/* Explicit, bounded read-only ArcGIS queries. No credentials or automatic refresh. */
let onlineBusy=false;
async function onlineJSON(url,params={},measure=null,signal){
 const started=performance.now();let status=null,bytes=null;
 const u=new URL(url); for(const [k,v] of Object.entries(params))u.searchParams.set(k,String(v));
 const ctl=new AbortController(), timer=setTimeout(()=>ctl.abort(),20000);
 const abort=()=>ctl.abort();signal?.addEventListener('abort',abort,{once:true});if(signal?.aborted)abort();
 try {const r=await fetch(u,{signal:ctl.signal,credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer'});status=r.status;if(!r.ok)throw Error('HTTP '+r.status);let x;if(measure){const raw=await r.arrayBuffer();bytes=raw.byteLength;x=JSON.parse(new TextDecoder().decode(raw));}else{x=await r.json();}if(x.error)throw Error('Serviço retornou erro '+(x.error.code||''));return x}finally{clearTimeout(timer);signal?.removeEventListener('abort',abort);measure?.({status,body_bytes:bytes,complete:bytes!==null,duration_ms:Math.round(performance.now()-started)});}
}
async function renderOnline(scope=false){
 const carOnly=Boolean(scope), federal=scope==='federal', estadual=scope==='estadual';
 open(carOnly?'car':'layers',federal?'SICAR federal · MS':estadual?'CAR-MS estadual · MS':'Outras fontes oficiais online');
 body.innerHTML='<div class="hint">Consulta experimental: aproxime o mapa da área de interesse antes de consultar. Somente a extensão visível é enviada ao serviço oficial. Sem solicitação de nomes, CPF ou CNPJ. Dados temporários nesta sessão; não representam validação cadastral.</div><p><b>Limite:</b> 500 feições por consulta. Se o total for maior, reduza a área. Não há downloads automáticos.</p><div id="onlineform">Carregando catálogo…</div><div class="buttons"><button id="onlineback">Voltar</button><button id="onlinezoom">Ajustar mapa</button></div>';
 $('onlineback').onclick=()=>carOnly?renderCar():renderLayers();$('onlinezoom').onclick=close;
 const target=$('onlineform');try{let defs=await fetchJson('data/online-sources.json');if(!target.isConnected)return;defs=defs.filter(d=>federal?d.group==='CAR'&&d.protocol==='wfs':estadual?d.group==='CAR'&&d.protocol!=='wfs':d.group!=='CAR');target.innerHTML='<label for="onlinelayer">Camada oficial</label><select id="onlinelayer">'+defs.map(d=>`<option value="${esc(d.id)}">${esc(d.name)}</option>`).join('')+'</select><div class="buttons"><button id="onlinequery" class="primary">Consultar área visível</button><button id="onlineclear">Remover camada</button></div><p id="onlinestatus" role="status" class="muted">Conexão ao serviço ainda não testada nesta versão.</p><p><a id="onlinelink" target="_blank" rel="noopener noreferrer">Abrir serviço oficial</a></p>';
 let selected=()=>defs.find(d=>d.id===$('onlinelayer').value);let sync=()=>{$('onlinelink').href=selected().url};sync();$('onlinelayer').onchange=sync;
 $('onlineclear').onclick=()=>{let d=selected();enabled.delete(d.id);data.delete(d.id);catalog=catalog.filter(m=>m.id!==d.id);if(chosen?.m.id===d.id)chosen=null;requestDraw();$('onlinestatus').textContent='Camada removida desta sessão.'};
 $('onlinequery').onclick=async()=>{if(onlineBusy)return;let d=selected(), status=$('onlinestatus'),btn=$('onlinequery'),b=bounds().map(v=>Math.round(v*1e5)/1e5);if(b[2]-b[0]>.65||b[3]-b[1]>.65){status.textContent='Aproxime o mapa: a extensão máxima é 0,65° por eixo.';return}onlineBusy=true;btn.disabled=true;status.textContent='Verificando metadados e total de feições…';try{
  if(d.protocol==='wfs'){
   let start=performance.now(),fs=await loadFederal(d,b);
   publishOnline(d,fs,'Perímetros do SICAR federal (MS); consulta por área visível, temporária. Não é inventário completo nem prova de regularidade.');
   status.textContent=fs.length+' imóveis SICAR federal (MS) recebidos; '+Math.round(performance.now()-start)+' ms.';return;
  }
  const md=await onlineJSON(d.url,{f:'json'});if(!String(md.supportedQueryFormats||'').toLowerCase().includes('geojson'))throw Error('GeoJSON não anunciado pelo serviço.');
  const oid=(md.fields||[]).find(f=>f.type==='esriFieldTypeOID')?.name;if(!oid)throw Error('Identificador técnico não disponível.');
  const allow=new Set(['codigosicar','classe','municipio','situcaocadastro','area_ha','bioma','nome_bioma','codigo','nome_rio','tipo','finalidade','vazao','unidade','nome_estacao']);
  const fields=[oid,...(md.fields||[]).map(f=>f.name).filter(n=>allow.has(n.toLowerCase())&&n!==oid)];
  const q={where:'1=1',geometry:b.join(','),geometryType:'esriGeometryEnvelope',inSR:4326,spatialRel:'esriSpatialRelIntersects'};
  let n=await onlineJSON(d.url+'/query',{...q,f:'json',returnCountOnly:true,returnGeometry:false});if(!Number.isInteger(n.count)||n.count<0)throw Error('Total indisponível.');if(n.count>500)throw Error(n.count+' feições. Reduza a área antes de baixar.');
  let start=performance.now(), x=n.count?await onlineJSON(d.url+'/query',{...q,f:'geojson',outFields:fields.join(','),returnGeometry:true,outSR:4326,resultRecordCount:500,maxAllowableOffset:0.00003,geometryPrecision:6}):{type:'FeatureCollection',features:[]};
  if(x.type!=='FeatureCollection'||!Array.isArray(x.features)||x.features.length!==n.count||x.exceededTransferLimit)throw Error('Resposta incompleta ou inconsistente.');
  let fs=x.features.map((f,i)=>{if(!f.geometry||!['Point','MultiPoint','LineString','MultiLineString','Polygon','MultiPolygon'].includes(f.geometry.type))throw Error('Geometria não suportada.');let bb=[Infinity,Infinity,-Infinity,-Infinity];scanCoords(f.geometry.coordinates,bb);if(!bb.every(Number.isFinite))throw Error('Geometria vazia.');return {type:'Feature',id:String(i),geometry:f.geometry,bbox:bb,properties:Object.fromEntries(Object.entries(f.properties||{}).filter(([k])=>fields.includes(k)))} });
  publishOnline(d,fs,'Recorte por interseção com envelope; geometria generalizada para visualização. Não é inventário estadual nem prova de regularidade. Dados temporários.');status.textContent=fs.length+' feições recebidas nesta sessão; consulta de geometria '+Math.round(performance.now()-start)+' ms.';
 }catch(e){status.textContent='Consulta não concluída: '+e.message+' Verifique a conexão ou abra a fonte oficial.'}finally{onlineBusy=false;btn.disabled=false}};
 }catch(e){target.textContent='Catálogo online indisponível.'}
}

function publishOnline(d,fs,note){let m={...d,group:d.group+' · online',count:fs.length,date:new Date().toISOString(),note,license:'Condições do serviço oficial; verificar antes de redistribuir.'};catalog=catalog.filter(m=>m.id!==d.id);catalog.push(m);data.set(d.id,{type:'FeatureCollection',features:fs});enabled.add(d.id);if(chosen?.m.id===d.id)chosen=null;hexMode=false;$('mode').setAttribute('aria-pressed','false');$('mode').textContent='⌕ Feição';requestDraw();}
