// Lightweight DOM-contract smoke test, not a visual/browser rendering test.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class E {
 constructor(tag){this.tagName=tag;this.children=[];this.attributes={};this.style={setProperty(){}};this.dataset={};this.className="";this.classList={add:()=>{},remove:()=>{}};this.isConnected=true;this.content={cloneNode(){return new E("fragment")}};}
 append(...nodes){for(const node of nodes){if(Array.isArray(node))throw Error("Array passed directly to append; DOM would stringify it");this.children.push(node)}}
 setAttribute(k,v){this.attributes[k]=v}
 addEventListener(){}
 replaceChildren(...nodes){this.children=[];this.append(...nodes)}
 focus(){}
}
const els=new Map();
const doc={body:{insertBefore(){}},createElement:t=>new E(t),createTextNode:t=>String(t),getElementById:k=>{if(!els.has(k))els.set(k,new E(k));return els.get(k)},addEventListener(){},activeElement:null};
const file=process.argv[2]||"demo.html";
const html=fs.readFileSync(file,"utf8");
const payload=html.match(/<script id="inventory-data" type="application\/json">(.*?)<\/script>/s)[1];
doc.getElementById("inventory-data").textContent=payload;
const context=vm.createContext({document:doc,Node:E,requestAnimationFrame:()=>{},ResizeObserver:class{observe(){}disconnect(){}},console,assert,ShareCore:require("../showmyrig/share-core.js")});
const js=html.match(/^<script id="explorer-runtime">(.*?)^<\/script>/ms)[1];
vm.runInContext(js+`
for(const [v] of VIEWS){navigate(v);assert.ok($("view").children.length, v);}
if(D.objects.some(o=>o.name==="Knowledge ingress")){
 const routes=topologyPaths(D.objects,"backends").paths;
 assert.ok(routes.some(p=>p.ids.map(id=>byId.get(id).type).join(",")==="ingress,service,endpoint-slice,pod"));
 assert.ok(topologyPaths(D.objects,"ownership").paths.some(p=>p.ids.map(id=>byId.get(id).type).join(",")==="pod,replicaset,deployment"));
 assert.ok(topologyPaths(D.objects,"dependencies").paths.some(p=>p.ids.map(id=>byId.get(id).type).join(",")==="pod,pvc,pv"));
}
for(const snapshot of D.snapshots){state.scope=snapshot.id;for(const [v] of VIEWS)navigate(v);}
state.scope="";state.query="not present";for(const [v] of VIEWS)navigate(v);
state.query="";if(D.objects.length){openDrawer(D.objects[0].id);assert.ok($("drawer").children.length);closeDrawer();navigate("share");shareSetObjects([D.objects[0].id],true);assert.equal(getProjection().objects.length,1);shareSetObjects([D.objects[0].id],false);assert.equal(getProjection().objects.length,0);}
`,context);
console.log("DOM smoke passed: "+file);
