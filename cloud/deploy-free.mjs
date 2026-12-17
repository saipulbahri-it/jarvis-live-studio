// Deploy only to the previously verified NEW Free account.
// Node.js 22+, standard library; no CLI dependency. Does not purchase anything.
import {readFile} from "node:fs/promises";
import {randomBytes} from "node:crypto";
import {fileURLToPath} from "node:url";

const ACCOUNT="e7d4a3d99603fd0c0b8cd85b3a6c9831";
const DB_ID="0c17972d-5731-4035-8ec0-8a0b09a1d8a7";
const NAME="jarvis-cloud-v05-free";
const TOKEN=process.env.CLOUDFLARE_API_TOKEN;
const root="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT;
if(process.env.CLOUDFLARE_ACCOUNT_ID!==ACCOUNT)throw Error("Wrong target account. Refusing deployment.");
if(!TOKEN)throw Error("Set CLOUDFLARE_API_TOKEN securely in your environment.");
if(process.env.JARVIS_FREE_PLAN_CONFIRMED!=="yes")throw Error("Verify current Workers Free plan and no paid overage in target account first.");
async function api(method,path,body){
  const headers={Authorization:"Bearer "+TOKEN};
  if(body!==undefined&&!(body instanceof FormData)){headers["Content-Type"]="application/json";body=JSON.stringify(body)}
  const res=await fetch(root+path,{method,headers,body,redirect:"error",signal:AbortSignal.timeout(60000)});
  const data=await res.json();
  if(!res.ok||!data.success)throw Error(method+" "+path+": HTTP "+res.status+" "+(data.errors??[]).map(x=>x.code).join(","));
  return data.result;
}
async function sql(query,params=[]){
  const rows=await api("POST","/d1/database/"+DB_ID+"/query",{sql:query,params});
  if(!Array.isArray(rows)||rows.some(x=>!x.success))throw Error("D1 statement failed");
  return rows[0]?.results??[];
}
const db=await api("GET","/d1/database/"+DB_ID);
if(db.name!==NAME)throw Error("D1 database mismatch");
const workers=await api("GET","/workers/scripts");
if(workers.some(x=>x.id===NAME))throw Error("Worker already exists; inspect before redeploying. No overwrite.");
const sub=await api("GET","/workers/subdomain");
if(!sub.subdomain)throw Error("Register a free workers.dev subdomain for the NEW account first.");
await sql("CREATE TABLE IF NOT EXISTS quota (bucket TEXT PRIMARY KEY, used INTEGER NOT NULL CHECK(used>=0))");
await sql("CREATE TABLE IF NOT EXISTS memory (id INTEGER PRIMARY KEY AUTOINCREMENT, note TEXT NOT NULL CHECK(length(note)<=500), created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)");
const cols=await sql("PRAGMA table_info(memory)");
if(!cols.some(c=>c.name==="id"&&c.pk===1)||!cols.some(c=>c.name==="note"))throw Error("Existing memory table schema unexpected; no destructive changes.");
if(!cols.some(c=>c.name==="created")){
  const count=await sql("SELECT COUNT(*) AS n FROM memory");
  if(Number(count[0]?.n)!==0)throw Error("Memory table contains data; manual non-destructive migration needed.");
  // SQLite does not allow non-constant DEFAULT on ALTER TABLE; use a nullable column
  // and an AFTER INSERT trigger on the previously empty partial table.
  await sql("ALTER TABLE memory ADD COLUMN created TEXT");
}
await sql("CREATE TRIGGER IF NOT EXISTS jarvis_memory_created AFTER INSERT ON memory WHEN NEW.created IS NULL BEGIN UPDATE memory SET created=CURRENT_TIMESTAMP WHERE id=NEW.id; END");
const owner=process.env.JARVIS_ACCESS_TOKEN||randomBytes(32).toString("hex");
if(owner.length<32||owner.length>256)throw Error("Owner token must be 32–256 characters");
const bindings=[{type:"ai",name:"AI"},{type:"d1",name:"DB",id:DB_ID},{type:"plain_text",name:"FREE_PLAN_CONFIRMED",text:"yes"},{type:"secret_text",name:"JARVIS_ACCESS_TOKEN",text:owner}];
// Provider keys are optional. LiveAvatar code allows sandbox only.
// Simli remains disabled unless its free-only plan is explicitly confirmed.
if(process.env.LIVEAVATAR_API_KEY)bindings.push({type:"secret_text",name:"LIVEAVATAR_API_KEY",text:process.env.LIVEAVATAR_API_KEY});
if(process.env.SIMLI_FREE_CONFIRMED==="yes"&&process.env.SIMLI_API_KEY&&process.env.SIMLI_FACE_ID){
  bindings.push({type:"secret_text",name:"SIMLI_API_KEY",text:process.env.SIMLI_API_KEY},{type:"plain_text",name:"SIMLI_FACE_ID",text:process.env.SIMLI_FACE_ID},{type:"plain_text",name:"SIMLI_FREE_CONFIRMED",text:"yes"});
}
if(process.env.GEMINI_FREE_CONFIRMED==="yes"&&process.env.GEMINI_API_KEY){
  bindings.push({type:"secret_text",name:"GEMINI_API_KEY",text:process.env.GEMINI_API_KEY},{type:"plain_text",name:"GEMINI_FREE_CONFIRMED",text:"yes"});
}
const form=new FormData();
form.append("metadata",new Blob([JSON.stringify({main_module:"worker.mjs",compatibility_date:"2026-12-16",bindings,observability:{enabled:false}})],{type:"application/json"}));
for(const name of ["worker.mjs","ui.mjs","pwa.mjs"]){
  const bytes=await readFile(fileURLToPath(new URL("./"+name,import.meta.url)));
  form.append(name,new Blob([bytes],{type:"application/javascript+module"}),name);
}
if(!process.env.JARVIS_ACCESS_TOKEN)throw Error("Set JARVIS_ACCESS_TOKEN before deployment; do not risk losing generated credentials.");
await api("PUT","/workers/scripts/"+NAME,form);
await api("POST","/workers/scripts/"+NAME+"/subdomain",{enabled:true,previews_enabled:false});
const url="https://"+NAME+"."+sub.subdomain+".workers.dev";
console.log("Deployed:",url);
const response=await fetch(url+"/health",{signal:AbortSignal.timeout(20000)});
console.log("Health:",response.status,await response.text());
const auth=await fetch(url+"/api/status",{method:"POST",headers:{Authorization:"Bearer "+owner,Origin:url,"Content-Type":"application/json"},body:"{}",signal:AbortSignal.timeout(20000)});
console.log("Owner status:",auth.status,await auth.text());
if(!response.ok||!auth.ok)throw Error("Deployment created; verification failed. Inspect dashboard.");
