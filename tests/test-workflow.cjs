const assert=require("node:assert/strict");
const W=require("../showmyrig/workflow-core.js");
const S=require("../showmyrig/share-core.js");
const o=(id,type,extra={})=>({id,type,name:id,snapshot:"source",group:type==="agent"?"Agents":type==="hitl"?"Governance":"Workflows",attributes:{},...extra});
const e=(source,target,type,proof="konfiguriert")=>({source,target,type,proof});
const data={objects:[
 o("trigger","zeitplan"),o("wf","workflow"),o("a","workflow-schritt"),o("b","workflow-schritt"),o("c","workflow-schritt"),
 o("gate","hitl"),o("ok","workflow-schritt"),o("deny","workflow-schritt"),o("agent1","agent"),o("agent2","agent"),
 o("role","rolle"),o("tool","werkzeug"),o("unrelated","workflow"),o("outside","workflow-schritt")],
 edges:[
 e("trigger","wf","triggers"),e("trigger","unrelated","triggers"),e("unrelated","outside","startet"),
 e("wf","a","startet"),e("a","b","on_success"),e("a","c","on_failure"),e("b","gate","handoff"),e("c","gate","handoff"),
 e("gate","ok","on_approval"),e("gate","deny","on_rejection"),e("a","agent1","configured_for"),
 e("b","agent2","nutzt"),e("c","agent1","assigned_to"),e("c","agent2","uses"),e("gate","role","approved_by"),e("ok","tool","uses"),
 e("agent1","agent2","delegates_to"),e("agent2","agent1","depends_on"),e("wf","missing","startet"),
 e("wf","a","startet") ]};
const m=W.model(data,"wf");
const nodes=new Map(m.nodes.map(n=>[n.id,n]));
assert.equal(m.nodes.length,8);
assert.ok(!nodes.has("unrelated")&&!nodes.has("outside")&&!nodes.has("missing"));
assert.equal(nodes.get("trigger").rank,0);assert.equal(nodes.get("wf").rank,1);
assert.equal(nodes.get("b").rank,nodes.get("c").rank);
assert.equal(nodes.get("gate").rank,nodes.get("c").rank+1);
assert.equal(nodes.get("ok").rank,nodes.get("deny").rank);
assert.equal(nodes.get("gate").lane,"human");
assert.equal(nodes.get("a").lane,"agent:agent1");
assert.equal(nodes.get("c").lane,"multi");
assert.equal(nodes.get("gate").approvers[0].target,"role");
assert.equal(nodes.get("ok").resources[0].target,"tool");
assert.equal(m.branches,2);assert.equal(m.unranked,false);
assert.equal(W.collaborations(data).length,1);
assert.equal(W.collaborations(data)[0].type,"delegates_to");
assert.equal(W.model(data,"missing"),null);
const cyclic=W.model({...data,edges:[...data.edges,e("deny","a","handoff")]},"wf");
assert.ok(cyclic.unranked);
assert.ok(cyclic.nodes.find(n=>n.id==="a").unranked);
assert.ok(cyclic.nodes.find(n=>n.id==="ok").unranked);
assert.ok(!cyclic.nodes.find(n=>n.id==="wf").unranked);
assert.ok(cyclic.edges.some(e=>e.source==="deny"&&e.target==="a"));
assert.equal(W.model(data,"wf",3).truncated,true);
assert.equal(W.model(data,"wf",3).nodes.length,3);
const subset=S.project({...data,snapshots:[]},{ids:["wf","a","agent1"],edgeIndexes:[3,10]});
const w=W.model(subset,subset.objects.find(o=>o.type==="workflow").id);
assert.equal(w.nodes.length,2);
assert.ok(w.nodes.some(n=>n.lane.startsWith("agent:")));
assert.ok(!JSON.stringify(subset).includes("agent2"));
for(const starter of ["infrastructure","agents","workflows"]){
 const ids=S.presetIds(data.objects,starter);
 const p=S.project(data,{ids});
 assert.equal(p.edges.length,0);
 assert.ok(p.objects.every(o=>!o.version&&!o.purpose&&!o.status&&!Object.keys(o.attributes).length));
}
assert.deepEqual(S.presetIds(data.objects,"unknown"),[]);
console.log("Workflow model: branching, join, actor references, HITL, cycle, cap, explicit collaboration and shared projection passed.");
