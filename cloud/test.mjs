import test from "node:test";
import assert from "node:assert/strict";
import worker,{authorized,quota,geminiChat} from "./worker.mjs";
const key="x".repeat(40),env={JARVIS_ACCESS_TOKEN:key};
function req(path,auth=true,origin="https://jarvis.test",body={}){return new Request("https://jarvis.test"+path,{method:"POST",headers:{"Content-Type":"application/json",Origin:origin,...(auth?{Authorization:"Bearer "+key}:{})},body:JSON.stringify(body)})}
test("public demo and health",async()=>{assert.equal((await worker.fetch(new Request("https://jarvis.test/"),{})).status,200);assert.equal((await worker.fetch(new Request("https://jarvis.test/health"),{})).status,200)});
test("auth denied",async()=>{assert.equal(await authorized(req("/api/status",false),env),false);assert.equal((await worker.fetch(req("/api/status",false),env)).status,401);assert.equal((await worker.fetch(req("/api/status",true,"https://evil.test"),env)).status,403)});
test("real services fail closed",async()=>{assert.equal((await worker.fetch(req("/api/chat",true,undefined,{text:"hi"}),env)).status,403);assert.equal((await worker.fetch(req("/api/status"),env)).status,200)});
test("quota exhausted",async()=>{const mock={DB:{prepare:()=>({bind:()=>({first:async()=>null})})}};assert.equal(await quota(mock,"chat",10),null)});
test("sandbox only",async()=>{const e={...env,FREE_PLAN_CONFIRMED:"yes",LIVEAVATAR_API_KEY:"fake"};assert.equal((await worker.fetch(req("/api/live/start",true,undefined,{consent:true,sandbox:false}),e)).status,403)});
test("simli locked without free confirmation",async()=>{const e={...env,FREE_PLAN_CONFIRMED:"yes",SIMLI_API_KEY:"fake",SIMLI_FACE_ID:"fake"};assert.equal((await worker.fetch(req("/api/simli/start",true,undefined,{consent:true}),e)).status,403)});

test("Gemini disabled without confirmed Free project",async()=>{
 const e={...env,FREE_PLAN_CONFIRMED:"yes",GEMINI_API_KEY:"fake"};
 assert.equal((await worker.fetch(req("/api/chat",true,undefined,{text:"hello",provider:"gemini",geminiConsent:true}),e)).status,403);
});
test("Gemini requires explicit data consent",async()=>{
 const e={...env,FREE_PLAN_CONFIRMED:"yes",GEMINI_API_KEY:"fake",GEMINI_FREE_CONFIRMED:"yes"};
 assert.equal((await worker.fetch(req("/api/chat",true,undefined,{text:"hello",provider:"gemini"}),e)).status,403);
});
test("Gemini REST text and image mapping; secret only in header",async()=>{
 const answer=await geminiChat([{role:"system",content:"be brief"},{role:"user",content:[{type:"text",text:"What is this?"},{type:"image_url",image_url:{url:"data:image/jpeg;base64,AA=="}}]}],"mock-key",async(url,opts)=>{
  assert.equal(url,"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent");
  assert.equal(opts.headers["x-goog-api-key"],"mock-key");
  assert.equal(opts.redirect,"error");
  assert.ok(!opts.body.includes("mock-key"));
  const d=JSON.parse(opts.body);assert.equal(d.contents[0].parts[1].inlineData.data,"AA==");
  return Response.json({candidates:[{content:{parts:[{thought:true,text:"hidden"},{text:"visible answer"}]}}]});
 });
 assert.equal(answer,"visible answer");
});
test("Gemini upstream error does not auto-retry",async()=>{
 let calls=0;await assert.rejects(()=>geminiChat([{role:"user",content:"hello"}],"mock-key",async()=>{calls++;return new Response("",{status:429})}),/Gemini HTTP 429/);
 assert.equal(calls,1);
});

test("PWA manifest and icons",async()=>{
 const root="https://jarvis.test";
 const get=path=>worker.fetch(new Request(root+path),{});
 const m=await(await get("/manifest.webmanifest")).json();
 assert.equal(m.display,"standalone");assert.equal(m.scope,"/");assert.equal(m.start_url,"/");
 for(const [p,n] of [["/icon-192.png",192],["/icon-512.png",512],["/icon-maskable.png",512],["/apple-touch-icon.png",180]]){
  const res=await get(p);assert.equal(res.headers.get("Content-Type"),"image/png");
  const b=new Uint8Array(await res.arrayBuffer());assert.deepEqual([...b.slice(0,8)],[137,80,78,71,13,10,26,10]);
  assert.equal(new DataView(b.buffer).getUint32(16),n);assert.equal(new DataView(b.buffer).getUint32(20),n);
 }
 const home=await(await get("/")).text();assert.match(home,/rel="manifest"/);assert.match(home,/apple-touch-icon/);
});
test("service worker static-only policy",async()=>{
 const r=await worker.fetch(new Request("https://jarvis.test/sw.js"),{});
 assert.equal(r.headers.get("Service-Worker-Allowed"),"/");
 const s=await r.text();assert.match(s,/r.method!=="GET"/);assert.match(s,/r.headers.has\("Authorization"\)/);assert.match(s,/SHELL.includes\(u.pathname\)/);assert.doesNotMatch(s,/\/api\//);
});
