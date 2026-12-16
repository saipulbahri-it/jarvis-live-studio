import test from "node:test";
import assert from "node:assert/strict";
import worker,{authorized,quota} from "./worker.mjs";
const key="x".repeat(40),env={JARVIS_ACCESS_TOKEN:key};
function req(path,auth=true,origin="https://jarvis.test",body={}){return new Request("https://jarvis.test"+path,{method:"POST",headers:{"Content-Type":"application/json",Origin:origin,...(auth?{Authorization:"Bearer "+key}:{})},body:JSON.stringify(body)})}
test("public demo and health",async()=>{assert.equal((await worker.fetch(new Request("https://jarvis.test/"),{})).status,200);assert.equal((await worker.fetch(new Request("https://jarvis.test/health"),{})).status,200)});
test("auth denied",async()=>{assert.equal(await authorized(req("/api/status",false),env),false);assert.equal((await worker.fetch(req("/api/status",false),env)).status,401);assert.equal((await worker.fetch(req("/api/status",true,"https://evil.test"),env)).status,403)});
test("real services fail closed",async()=>{assert.equal((await worker.fetch(req("/api/chat",true,undefined,{text:"hi"}),env)).status,403);assert.equal((await worker.fetch(req("/api/status"),env)).status,200)});
test("quota exhausted",async()=>{const mock={DB:{prepare:()=>({bind:()=>({first:async()=>null})})}};assert.equal(await quota(mock,"chat",10),null)});
test("sandbox only",async()=>{const e={...env,FREE_PLAN_CONFIRMED:"yes",LIVEAVATAR_API_KEY:"fake"};assert.equal((await worker.fetch(req("/api/live/start",true,undefined,{consent:true,sandbox:false}),e)).status,403)});
test("simli locked without free confirmation",async()=>{const e={...env,FREE_PLAN_CONFIRMED:"yes",SIMLI_API_KEY:"fake",SIMLI_FACE_ID:"fake"};assert.equal((await worker.fetch(req("/api/simli/start",true,undefined,{consent:true}),e)).status,403)});
