/* Pure workflow layout: only explicit steps, control references and actor relations. */
(function(root,factory){
 const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.WorkflowCore=api;
})(typeof globalThis==="object"?globalThis:this,function(){
 "use strict";
 const FLOW=new Set(["workflow","workflow-schritt","ausloeser","trigger","zeitplan","hitl","hitl-zustand"]);
 const TRIGGER=new Set(["ausloeser","trigger","zeitplan"]);
 const HUMAN=new Set(["hitl","hitl-zustand"]);
 const CONTROL=new Set(["startet","triggers","übergibt_an","uebergibt_an","handoff","on_success","on_failure","on_approval","on_rejection"]);
 const ACTOR=new Set(["nutzt","uses","configured_for","assigned_to"]);
 const APPROVAL=new Set(["freigegeben_durch","approved_by"]);
 const RESOURCE=new Set(["nutzt","uses","configured_skill","liest","schreibt","reads","writes","produces"]);
 const COLLAB=new Set(["übergibt_an","uebergibt_an","handoff","delegates_to"]);
 function model(data,rootId,limit=24){
  const byId=new Map(data.objects.map(o=>[o.id,o])),root=byId.get(rootId);
  if(!root||root.type!=="workflow")return null;
  const outgoing=new Map(),incoming=new Map();
  for(const e of data.edges){
   if(!byId.has(e.source)||!byId.has(e.target))continue;
   if(!outgoing.has(e.source))outgoing.set(e.source,[]);outgoing.get(e.source).push(e);
   if(!incoming.has(e.target))incoming.set(e.target,[]);incoming.get(e.target).push(e);
  }
  const cap=Math.min(80,Math.max(1,limit)),ids=new Set([rootId]),queue=[rootId];let truncated=false;
  // An incoming trigger is an entry reference for this root only. Do not
  // traverse its other workflows, or infer membership from step names.
  for(const e of incoming.get(rootId)||[]){
   if(!CONTROL.has(e.type)||!TRIGGER.has(byId.get(e.source).type)||ids.has(e.source))continue;
   if(ids.size>=cap){truncated=true;continue} ids.add(e.source);
  }
  for(let i=0;i<queue.length;i++){
   for(const e of outgoing.get(queue[i])||[]){
    if(!CONTROL.has(e.type)||!FLOW.has(byId.get(e.target).type)||ids.has(e.target))continue;
    if(ids.size>=cap){truncated=true;continue} ids.add(e.target);queue.push(e.target);
   }
  }
  const edges=[],seen=new Set();
  for(const id of ids)for(const e of outgoing.get(id)||[]){
   if(!CONTROL.has(e.type)||!ids.has(e.target))continue;
   const key=JSON.stringify([e.source,e.target,e.type,e.proof]);
   if(!seen.has(key)){seen.add(key);edges.push({...e})}
  }
  // Topological columns are layout ranks, not timestamps. Nodes in a cycle
  // or downstream of a cycle are explicitly left unranked.
  const neighbors=new Map(),indegree=new Map([...ids].map(id=>[id,0])),ranks=new Map([...ids].map(id=>[id,0]));
  const pairs=new Set();
  for(const e of edges){
   const key=JSON.stringify([e.source,e.target]);if(pairs.has(key))continue;pairs.add(key);
   if(!neighbors.has(e.source))neighbors.set(e.source,[]);
   neighbors.get(e.source).push(e.target);indegree.set(e.target,indegree.get(e.target)+1);
  }
  const ready=[...ids].filter(id=>indegree.get(id)===0),ranked=new Set();
  for(let i=0;i<ready.length;i++){
   const id=ready[i];ranked.add(id);
   for(const next of neighbors.get(id)||[]){
    ranks.set(next,Math.max(ranks.get(next),ranks.get(id)+1));
    indegree.set(next,indegree.get(next)-1);
    if(indegree.get(next)===0)ready.push(next);
   }
  }
  const maxRank=Math.max(0,...[...ranked].map(id=>ranks.get(id)));
  const unranked=ranked.size!==ids.size;
  const nodes=[...ids].map(id=>{
   const o=byId.get(id),out=outgoing.get(id)||[];
   const actors=out.filter(e=>ACTOR.has(e.type)&&byId.get(e.target).type==="agent");
   const agentIds=[...new Set(actors.map(e=>e.target))];
   const approvers=out.filter(e=>APPROVAL.has(e.type)&&["rolle","identitaet","agent","hitl","hitl-zustand"].includes(byId.get(e.target).type));
   const resources=out.filter(e=>RESOURCE.has(e.type)&&!FLOW.has(byId.get(e.target).type)&&byId.get(e.target).type!=="agent"&&byId.get(e.target).type!=="boundary");
   let lane="unassigned";
   if(TRIGGER.has(o.type)||o.type==="workflow")lane="entry";
   else if(HUMAN.has(o.type))lane="human";
   else if(agentIds.length===1)lane="agent:"+agentIds[0];
   else if(agentIds.length>1)lane="multi";
   return {id,rank:ranked.has(id)?ranks.get(id):maxRank+1,unranked:!ranked.has(id),lane,actors,approvers,resources};
  });
  const lanes=[...new Set(nodes.map(n=>n.lane))].sort((a,b)=>{
   const rank=x=>x==="entry"?0:x.startsWith("agent:")?1:x==="multi"?2:x==="human"?3:4;
   return rank(a)-rank(b)||a.localeCompare(b);
  });
  const branches=[...neighbors.values()].filter(xs=>xs.length>1).length;
  return {rootId,nodes,edges,lanes,columnCount:maxRank+1+(unranked?1:0),unranked,truncated,branches};
 }
 function collaborations(data){
  const agents=new Set(data.objects.filter(o=>o.type==="agent").map(o=>o.id));
  return data.edges.filter(e=>COLLAB.has(e.type)&&agents.has(e.source)&&agents.has(e.target));
 }
 return {model,collaborations,CONTROL,ACTOR};
});
