'use strict';
/* Geographic graticule and optional OSM Carto reference. No prefetch or offline tile packages. */
const IvyReference=(()=>{
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 const latLimit=85.05112878;
 const tileX=(lon,z)=>(lon+180)/360*2**z;
 const tileY=(lat,z)=>(1-Math.asinh(Math.tan(clamp(lat,-latLimit,latLimit)*Math.PI/180))/Math.PI)/2*2**z;
 const tileLon=(x,z)=>x/2**z*360-180;
 const tileLat=(y,z)=>Math.atan(Math.sinh(Math.PI*(1-2*y/2**z)))*180/Math.PI;
 const gridSteps=[.0001,.0002,.0005,.001,.002,.005,.01,.02,.05,.1,.2,.5,1,2,5,10,20,30,45,90];
 const stepFor=(scale,minPx)=>gridSteps.find(s=>s*scale>=minPx)||90;
 const coord=(v,axis,d=4)=>Math.abs(v).toFixed(d).replace('.',',')+'° '+(axis==='lat'?(v<0?'S':'N'):(v<0?'O':'L'));
 const gridValues=(a,b,s)=>{let vals=[];for(let i=Math.ceil((a-1e-10)/s);i<=Math.floor((b+1e-10)/s)&&vals.length<100;i++)vals.push(i*s);return vals};
 function tilesFor(box,scale,k){
   let z=clamp(Math.round(Math.log2(360*k*scale/256)),3,17),tiles=[];
   const b=[clamp(box[0],-180,180),clamp(box[1],-latLimit,latLimit),clamp(box[2],-180,180),clamp(box[3],-latLimit,latLimit)];
   if(b[0]>=b[2]||b[1]>=b[3])return [];
   for(;z>=0;z--){let n=2**z,x0=clamp(Math.floor(tileX(b[0],z)),0,n-1),x1=clamp(Math.ceil(tileX(b[2],z))-1,0,n-1),y0=clamp(Math.floor(tileY(b[3],z)),0,n-1),y1=clamp(Math.ceil(tileY(b[1],z))-1,0,n-1);if((x1-x0+1)*(y1-y0+1)>36&&z>0)continue;
     for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)tiles.push({z,x,y,key:`${z}/${x}/${y}`});break;
   }return tiles;
 }
 // Export pure geometry helpers for offline unit tests.
 if(typeof document==='undefined')return {tileX,tileY,tileLon,tileLat,gridValues,stepFor,coord,tilesFor};
 let mode='local',grid=true,cache=new Map(),timer=0,signature='',visible=[],requested=new Set();
 const maxCache=96;
 function getPref(k,f){try{return localStorage.getItem(k)??f}catch{return f}}
 function setPref(k,v){try{localStorage.setItem(k,v)}catch{}}
 grid=getPref('ivy-reference-grid','1')!=='0';
 // Never automatically fetch external tiles on a fresh session. The user opts in.
 const background=()=>document.getElementById('osm-map');
 function refreshUI(){let a=$('osm-attribution'),a2=$('osm-attribution-status'),b=$('reference');a.hidden=mode==='local';a2.hidden=mode==='local';b.setAttribute('aria-pressed',String(mode!=='local'));}
 function setMode(v){if(!['local','osm','osm-gray'].includes(v))return;mode=v;signature='';clearTimeout(timer);visible=[];refreshUI();requestDraw();}
 function setGrid(v){grid=!!v;setPref('ivy-reference-grid',grid?'1':'0');requestDraw();}
 function status(){if(mode==='local')return 'Mapa territorial local';if(!navigator.onLine)return 'Sem conexão · fundo local';const loaded=visible.filter(t=>cache.get(t.key)?.state==='ready').length,failed=visible.filter(t=>cache.get(t.key)?.state==='error').length;return failed===visible.length&&failed?'OSM indisponível · fundo local':loaded===visible.length&&loaded?'OpenStreetMap · online':loaded?`OpenStreetMap · ${loaded}/${visible.length} blocos`:'OpenStreetMap · carregando…';}
 function updateStatus(){let s=$('osm-state');if(s)s.textContent=status();let p=$('reference-state');if(p)p.textContent=status();}
 function trim(){for(const [key,item] of cache){if(cache.size<=maxCache)break;if(!requested.has(key)&&item.state!=='loading')cache.delete(key)}}
 function requestTiles(ts){if(mode==='local'||!navigator.onLine)return;requested=new Set(ts.map(t=>t.key));for(const t of ts){let old=cache.get(t.key);if(old&&(old.state!=='error'||Date.now()-old.at<60000)){cache.delete(t.key);cache.set(t.key,old);continue}const im=new Image(),entry={im,state:'loading',at:Date.now()};cache.set(t.key,entry);im.referrerPolicy='strict-origin-when-cross-origin';im.onload=()=>{entry.state='ready';entry.at=Date.now();trim();requestDraw()};im.onerror=()=>{entry.state='error';entry.at=Date.now();trim();requestDraw()};im.src='https://tile.openstreetmap.org/'+t.key+'.png';}trim();}
 function paintTile(g,t,im){const x0=px([tileLon(t.x,t.z),0])[0],x1=px([tileLon(t.x+1,t.z),0])[0];const iw=im.naturalWidth,ih=im.naturalHeight;if(!iw||!ih)return;
   // Transform each raster strip from Web Mercator to IVY's geographic reference projection.
   // Thematic geometries retain the original lon/lat transform used for selection and calculations.
   for(let sy=0;sy<ih;sy+=8){let sh=Math.min(8,ih-sy),ya=px([0,tileLat(t.y+sy/ih,t.z)])[1],yb=px([0,tileLat(t.y+(sy+sh)/ih,t.z)])[1];if(yb<0||ya>H)continue;g.drawImage(im,0,sy,iw,sh,x0,ya,x1-x0,yb-ya+.15);}
 }
 function drawBase(){const b=background();if(b.width!==c.width)b.width=c.width;if(b.height!==c.height)b.height=c.height;let g=b.getContext('2d');g.setTransform(ratio,0,0,ratio,0,0);g.clearRect(0,0,W,H);b.hidden=mode==='local';if(mode==='local'||!navigator.onLine){visible=[];signature='';updateStatus();return false}
   visible=tilesFor(bounds(),camera.scale,K);const key=visible.map(t=>t.key).join(',');if(key!==signature){signature=key;clearTimeout(timer);timer=setTimeout(()=>requestTiles(visible),160)}
   g.filter=mode==='osm-gray'?'grayscale(1) contrast(.85) brightness(1.13)':'none';let has=false;for(const t of visible){let e=cache.get(t.key);if(e?.state==='ready'){paintTile(g,t,e.im);has=true}}g.filter='none';updateStatus();return has;
 }
 function drawGrid(){let label=$('coords');label.textContent='Centro: '+coord(camera.y,'lat')+' · '+coord(camera.x,'lon');if(!grid)return;let b=bounds(),s=stepFor(camera.scale*K,W<500?96:125),d=Math.max(0,Math.ceil(-Math.log10(s)));ctx.save();ctx.globalAlpha=1;ctx.lineWidth=.7;ctx.strokeStyle='#35594d88';ctx.setLineDash([3,5]);ctx.font='10px system-ui';ctx.fillStyle='#173e31';ctx.textBaseline='middle';const tag=(text,x,y,align)=>{ctx.textAlign=align;let w=ctx.measureText(text).width;ctx.fillStyle='#fffffff0';ctx.fillRect(align==='center'?x-w/2-3:x-3,y-7,w+6,14);ctx.fillStyle='#173e31';ctx.fillText(text,x,y)};
   for(let lon of gridValues(Math.max(-180,b[0]),Math.min(180,b[2]),s)){let x=px([lon,0])[0];ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();if(x>34&&x<W-34)tag(coord(lon,'lon',d),x,Math.max(16,H-66),'center')}
   for(let lat of gridValues(Math.max(-90,b[1]),Math.min(90,b[3]),s)){let y=px([0,lat])[1];ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();if(y>92&&y<H-83)tag(coord(lat,'lat',d),8,y,'left')}
   ctx.restore();}
 function render(){open('layers','Fundo de mapa e coordenadas');body.innerHTML=`<p class="lead">Escolha o fundo cartográfico. As camadas do CAR e as demais informações territoriais continuam independentes.</p><fieldset class="reference-options"><legend>Fundo cartográfico</legend><label><input type="radio" name="ivy-base" value="local" ${mode==='local'?'checked':''}> Mapa territorial local (sem internet)</label><label><input type="radio" name="ivy-base" value="osm" ${mode==='osm'?'checked':''}> OpenStreetMap · padrão</label><label><input type="radio" name="ivy-base" value="osm-gray" ${mode==='osm-gray'?'checked':''}> OpenStreetMap · cinza (mesma fonte, realce temático)</label></fieldset><p class="hint" id="reference-state">${esc(status())}</p><fieldset class="reference-options"><legend>Referências geográficas</legend><label><input type="checkbox" id="reference-grid" ${grid?'checked':''}> Mostrar grade de latitude e longitude</label><p class="muted">Coordenadas geográficas em graus decimais (WGS 84 / EPSG:4326). O intervalo acompanha o zoom. Não é a malha hexagonal de análise.</p></fieldset><p class="muted">OSM é um mapa de referência online, não uma fonte de limites cadastrais. Apenas blocos da vista atual são solicitados. Não é incluído em pacotes offline. O provedor recebe a extensão aproximada da vista; nenhum registro de campo é enviado.</p><p><a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a> · <a href="https://operations.osmfoundation.org/policies/tiles/" target="_blank" rel="noopener">Política de uso</a> · <a href="https://www.openstreetmap.org/fixthemap" target="_blank" rel="noopener">Reportar erro</a></p><div class="buttons"><button id="reference-back">Voltar às camadas</button><button id="reference-close" class="primary">Ver mapa</button></div>`;body.querySelectorAll('[name=ivy-base]').forEach(e=>e.onchange=()=>setMode(e.value));$('reference-grid').onchange=e=>setGrid(e.target.checked);$('reference-back').onclick=()=>renderLayers();$('reference-close').onclick=close;}
 function legendHtml(){return `<section class="legendblock"><h3>Fundo e referências</h3><p>${esc(status())}</p><p>Grade geográfica: ${grid?'visível':'oculta'}. Coordenadas WGS 84.</p><button id="legend-reference">Alterar fundo / grade</button></section>`;}
 $('reference').onclick=()=>{if(IvyField.canLeave())render()};refreshUI();window.addEventListener('online',()=>{signature='';requestDraw()});window.addEventListener('offline',()=>{clearTimeout(timer);requestDraw()});
 return {drawBase,drawGrid,render,legendHtml,gridValues,stepFor,coord,tilesFor,tileLat,tileLon,tileX,tileY};
})();
if(typeof module!=='undefined')module.exports=IvyReference;
