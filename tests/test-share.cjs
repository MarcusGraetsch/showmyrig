const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const S=require("../showmyrig/share-core.js");
const hidden="PRIVATE-SENTINEL-MUST-NOT-LEAK";
const source={schema:"explorer-1",snapshots:[{id:"private-machine-a",date:"2026-12-01",count:54321}],findings:[{title:hidden}],coverage:[{status:hidden}],tables:[{name:hidden}],warnings:[{target:hidden}],bom:[{name:hidden}],objects:[
{id:"private-agent-id",local_id:"private-source-id",snapshot:"private-machine-a",type:"agent",group:"Agents",name:"Rook Private Label",purpose:hidden,version:"2.1",status:"active",attributes:{port:"8080",namespace:hidden,unlisted:hidden},evidence:[{reference:hidden}],criticality:hidden,confidence:hidden,gap_count:991},
{id:"private-skill-id",snapshot:"private-machine-a",type:"skill",group:"Capabilities",name:"Search Private Label",attributes:{}},
{id:"private-db-id",snapshot:"private-machine-b",type:"datenspeicher",group:"Data & external",name:hidden,attributes:{}}],edges:[
{source:"private-agent-id",target:"private-skill-id",type:"nutzt",proof:"konfiguriert"},
{source:"private-agent-id",target:"private-db-id",type:"schreibt",proof:"beobachtet"},
{source:"private-skill-id",target:"private-db-id",type:"liest",proof:"beobachtet"},
{source:"private-db-id",target:"private-agent-id",type:"liest",proof:"beobachtet"}]};
const basic={ids:["private-agent-id","private-skill-id"],edgeIndexes:[0,1,2,3]};
function noLeak(model){const j=JSON.stringify(model);for(const t of [hidden,"private-agent-id","private-skill-id","private-db-id","private-source-id","private-machine-a","private-machine-b","54321","991","2026-12-01","Rook Private Label","Search Private Label"])assert.ok(!j.includes(t),t)}
// 1. default deny
assert.equal(S.project(source).objects.length,0);assert.equal(S.project(source).edges.length,0);
// 2. fields and hidden objects never copied; preserve internal links only
const m=S.project(source,basic);assert.equal(m.objects.length,2);assert.equal(m.edges.length,1);assert.equal(m.snapshots.length,1);assert.equal(m.snapshots[0].count,2);noLeak(m);
// 3. links are explicitly opt-in
assert.equal(S.project(source,{ids:basic.ids}).edges.length,0);
// 4. boundary option generic, no counts or identity of hidden source
const b=S.project(source,{...basic,boundary:true});assert.equal(b.objects.length,3);assert.equal(b.objects.filter(o=>o.id==="boundary").length,1);assert.ok(b.edges.filter(e=>e.source==="boundary"||e.target==="boundary").every(e=>e.type==="out-of-scope"&&e.proof==="unbekannt"));noLeak(b);
// 5. per-object allowlist and custom name; unlisted attrs always rejected
const meta=S.project(source,{...basic,objects:{"private-agent-id":{label:"Community Researcher",fields:["version"],attributeKeys:["port","unlisted"]}}});
assert.equal(meta.objects[0].name,"Community Researcher");assert.equal(meta.objects[0].version,"2.1");assert.deepEqual(meta.objects[0].attributes,{port:"8080"});noLeak(meta);
// 6. original name opt-in only
const named=S.project(source,{...basic,objects:{"private-agent-id":{fields:["name"]}}});assert.equal(named.objects[0].name,"Rook Private Label");
// 7. credential-like label redaction + XSS payload escape
const escaped=S.project(source,{...basic,objects:{"private-agent-id":{label:"secret=abcdef"},"private-skill-id":{label:"</script><img src=x onerror=alert(1)>"}}});
assert.equal(escaped.objects[0].name,"[redacted]");assert(!S.jsonForScript(escaped).includes("</script><img"));
assert.equal(JSON.parse(S.jsonForScript(escaped)).objects[1].name,"</script><img src=x onerror=alert(1)>");
// 9. New collector semantics survive explicit sharing without converting permissions into uses.
const agentRels=["configured_model","allows_skill","registered_with","configured_for","configured_skill","configured_in","located_on","owned_by","has_endpoint_slice","backend_ref","uses_claim","bound_to","uses_image","attached_to","mounts_volume"];
const typed={...source,edges:agentRels.map(type=>({source:"private-agent-id",target:"private-skill-id",type,proof:"konfiguriert"}))};
const typedShare=S.project(typed,{ids:basic.ids,edgeIndexes:agentRels.map((_,i)=>i)});
assert.deepEqual(typedShare.edges.map(e=>e.type),agentRels);noLeak(typedShare);
const runtime={...source,objects:[
{...source.objects[0],type:"container",group:"Runtime",attributes:{driver:"bridge"}},
{...source.objects[1],type:"volume",group:"Data & external"}],
edges:[{source:"private-agent-id",target:"private-skill-id",type:"mounts_volume",proof:"konfiguriert"}]};
const rt=S.project(runtime,{...basic,objects:{"private-agent-id":{attributeKeys:["driver"]}}});
assert.equal(rt.objects[0].type,"container");assert.equal(rt.objects[1].type,"volume");
assert.deepEqual(rt.objects[0].attributes,{driver:"bridge"});assert.equal(rt.edges[0].type,"mounts_volume");noLeak(rt);
// 8. produce actual standalone share artifact using static parts from the built demo.
const html=fs.readFileSync(path.resolve(__dirname,"../demo.html"),"utf8");
const part=(id)=>{const a=html.match(new RegExp('^<script id="'+id+'">(.*?)^</script>',"ms"));assert(a,id);return a[1]};
const parts={head:html.match(/<head>.*?<\/head>/s)[0],shell:html.match(/<template id="app-shell">.*?<\/template>/s)[0],core:part("share-core"),runtime:part("explorer-runtime")};
const standalone=S.htmlForShare(meta,parts);
for(const t of [hidden,"private-agent-id","private-machine-a","Rook Private Label","Example VPS","Research agent","Weekly research brief"])assert(!standalone.includes(t),"HTML leaked "+t);
const embedded=JSON.parse(standalone.match(/<script id="inventory-data" type="application\/json">(.*?)<\/script>/s)[1]);assert.deepEqual(embedded,meta);
assert.equal((standalone.match(/<script id="inventory-data" type="application\/json">/g)||[]).length,2,"one actual data block and one static generator string");
if(process.argv[2]){fs.writeFileSync(process.argv[2]+".json",JSON.stringify(meta,null,2));fs.writeFileSync(process.argv[2]+".html",standalone)}
console.log("10 selective-sharing scenarios passed (default deny, exact projection, links, boundary, attributes, name opt-in, escaping, HTML source isolation).");
