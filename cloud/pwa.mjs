export const MANIFEST={"id":"/","name":"Jarvis — Cloud Studio","short_name":"Jarvis","description":"Asisten percakapan, suara, dan kamera.","lang":"id","start_url":"/","scope":"/","display":"standalone","background_color":"#f8f7f4","theme_color":"#f8f7f4","icons":[{"src":"/icon-192.png","sizes":"192x192","type":"image/png","purpose":"any"},{"src":"/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"},{"src":"/icon-maskable.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]};
export const SERVICE_WORKER="\"use strict\";\nconst CACHE=\"jarvis-shell-v051\";\nconst SHELL=[\"/\",\"/app.js\",\"/manifest.webmanifest\",\"/icon-192.png\",\"/icon-512.png\",\"/icon-maskable.png\",\"/apple-touch-icon.png\"];\nself.addEventListener(\"install\",event=>{\n event.waitUntil((async()=>{const cache=await caches.open(CACHE);await cache.addAll(SHELL.map(path=>new Request(path,{cache:\"reload\"})));await self.skipWaiting()})());\n});\nself.addEventListener(\"activate\",event=>{\n event.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith(\"jarvis-shell-\")&&k!==CACHE)await caches.delete(k);await self.clients.claim()})());\n});\nself.addEventListener(\"fetch\",event=>{\n const r=event.request,u=new URL(r.url);\n if(r.method!==\"GET\"||u.origin!==self.location.origin||r.headers.has(\"Authorization\")||u.search||!SHELL.includes(u.pathname))return;\n if(r.mode===\"navigate\"&&u.pathname===\"/\"){\n   event.respondWith((async()=>{try{const response=await fetch(r);if(response.ok)try{await(await caches.open(CACHE)).put(\"/\",response.clone())}catch{}return response}catch{return await caches.match(\"/\")||Response.error()}})());\n }else{\n   event.respondWith((async()=>{try{const response=await fetch(r);if(response.ok)try{await(await caches.open(CACHE)).put(u.pathname,response.clone())}catch{}return response}catch{return await caches.match(u.pathname)||Response.error()}})());\n }\n});\n";
function be(v){return [(v>>>24)&255,(v>>>16)&255,(v>>>8)&255,v&255]}
function chunk(name,data){
 const type=Array.from(name,c=>c.charCodeAt(0));let crc=0xffffffff;
 for(const arr of [type,data])for(const v of arr){crc^=v;for(let k=0;k<8;k++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
 const out=new Uint8Array(12+data.length);out.set(be(data.length));out.set(type,4);out.set(data,8);out.set(be((crc^0xffffffff)>>>0),8+data.length);return out;
}
export async function iconPNG(n){
 if(![180,192,512].includes(n))throw Error("Unsupported icon");
 // Indexed PNG: background + 16 antialias shades, simple dark central Dot.
 const raw=new Uint8Array(n*(n+1)),palette=[];
 for(let i=0;i<=16;i++){let a=i/16;for(const [bg,fg] of [[248,34],[247,35],[244,32]])palette.push(Math.round(bg+(fg-bg)*a))}
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const d=Math.hypot((x+.5)/n-.5,(y+.5)/n-.5);raw[y*(n+1)+1+x]=Math.round(16*Math.min(1,Math.max(0,(.22-d)*n+.5)))}
 const compressed=new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream("deflate"))).arrayBuffer());
 const parts=[new Uint8Array([137,80,78,71,13,10,26,10]),chunk("IHDR",new Uint8Array([...be(n),...be(n),8,3,0,0,0])),chunk("PLTE",new Uint8Array(palette)),chunk("IDAT",compressed),chunk("IEND",new Uint8Array())];
 const total=new Uint8Array(parts.reduce((a,b)=>a+b.length,0));let offset=0;for(const p of parts){total.set(p,offset);offset+=p.length}return total;
}
