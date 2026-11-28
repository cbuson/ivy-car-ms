'use strict';
/* Federal: WFS only for MS. Local same-origin server; static hosting may require CORS. */
async function queryFederal(d,b){
 const ctl=new AbortController(),timer=setTimeout(()=>ctl.abort(),70000);
 try{
  if(location.hostname==='127.0.0.1' || location.hostname==='localhost'){
   const r=await fetch('/api/sicar-ms?bbox='+encodeURIComponent(b.join(',')),{signal:ctl.signal,cache:'no-store',credentials:'omit'});
   if(r.status===404)throw Error('Inicie com python scripts/servir.py (não http.server).');
   const x=await r.json();if(!r.ok||x.error)throw Error(x.error||'HTTP '+r.status);return x;
  }
  // Static hosting: direct WFS, subject to service CORS and availability.
  const fields=['cod_imovel','status_imovel','dat_criacao','data_atualizacao','area','condicao','uf','municipio','cod_municipio_ibge','m_fiscal','tipo_imovel'];
  const base={service:'WFS',version:'2.0.0',request:'GetFeature',typeNames:'sicar:sicar_imoveis_ms',CQL_FILTER:"uf='MS' AND BBOX(geo_area_imovel,"+b.join(',')+",'EPSG:4326')"};
  async function get(params){const u=new URL(d.url);for(const [k,v] of Object.entries({...base,...params}))u.searchParams.set(k,String(v));const r=await fetch(u,{signal:ctl.signal,cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'});if(!r.ok)throw Error('HTTP '+r.status);return r;}
  const xml=new DOMParser().parseFromString(await (await get({resultType:'hits'})).text(),'application/xml');
  const raw=xml.documentElement.getAttribute('numberMatched');if(!raw||!/^\d+$/.test(raw))throw Error('Contagem SICAR indisponível.');const n=Number(raw);if(n>500)throw Error(n+' imóveis. Reduza a área.');
  if(!n)return {type:'FeatureCollection',features:[],numberMatched:0};
  const r=await get({outputFormat:'application/json',srsName:'EPSG:4326',count:500,propertyName:[...fields,'geo_area_imovel'].join(',')});const blob=await r.blob();if(blob.size>16*1024*1024)throw Error('Resposta superior a 16 MiB. Reduza a área.');const x=JSON.parse(await blob.text());if(x.type!=='FeatureCollection'||!Array.isArray(x.features)||x.features.length!==n)throw Error('Resposta SICAR incompleta.');return {...x,numberMatched:n};
 }finally{clearTimeout(timer)}
}
async function loadFederal(d,b){
 const x=await queryFederal(d,b),fields=new Set(['cod_imovel','status_imovel','dat_criacao','data_atualizacao','area','condicao','uf','municipio','cod_municipio_ibge','m_fiscal','tipo_imovel']);
 if(x.type!=='FeatureCollection'||!Array.isArray(x.features)||x.features.length>500||x.features.length!==x.numberMatched)throw Error('Resposta SICAR incompleta.');
 return x.features.map((f,i)=>{const p=f.properties||{},g=f.geometry;if(p.uf!=='MS'||!String(p.cod_imovel||'').startsWith('MS-')||!g||!['Polygon','MultiPolygon'].includes(g.type))throw Error('Registro fora do escopo MS ou geometria inválida.');let bb=[Infinity,Infinity,-Infinity,-Infinity];scanCoords(g.coordinates,bb);if(!bb.every(Number.isFinite))throw Error('Geometria vazia.');return {type:'Feature',id:String(i),geometry:g,bbox:bb,properties:Object.fromEntries(Object.entries(p).filter(([k])=>fields.has(k)))}});
}
