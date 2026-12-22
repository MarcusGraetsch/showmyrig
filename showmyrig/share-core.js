/* ShowMyRig selective-share projection. Pure logic; usable in browser and Node. */
(function(root,factory){
  const api=factory();
  if(typeof module==="object"&&module.exports)module.exports=api;
  else root.ShareCore=api;
})(typeof globalThis==="object"?globalThis:this,function(){
  "use strict";
  const SCHEMA="showmyrig-share-1";
 const TYPES=new Set("vm host server node cluster kubernetes-cluster namespace netz netzwerk vertrauenszone container-laufzeit container workload pod deployment dienst service prozess paket software image operator ingress replicaset statefulset daemonset job endpoint-slice gitops-application gitops-project config-map secret service-account role role-binding cluster-role cluster-role-binding crd storage-class resource-quota limit-range dashboard board website cost-analysis workflow-engine git-service identity-provider connector agent-platform volume pvc pv plattform agent skill skill-katalog plugin werkzeug mcp-server modell datenspeicher memory datenbank externer-dienst api workflow workflow-schritt ausloeser zeitplan trigger repository pipeline artefakt rolle identitaet hitl hitl-zustand guardrail befund boundary".split(" "));
  const GROUPS=new Set(["Infrastructure","Runtime","Agents","Capabilities","Data & external","Workflows","Repositories","Governance","Other"]);
  const RELS=new Set("läuft_auf laeuft_auf nutzt startet übergibt_an uebergibt_an liest schreibt authentisiert_mit erzeugt_aus beschrieben_in freigegeben_durch geschützt_durch geschuetzt_durch enthaelt enthält enthalten_in depends_on verbindet_mit deployed_on installed_on runs_on uses contains triggers handoff reads writes configured_model allows_skill registered_with configured_for configured_skill located_on configured_in configured_from allows_repository owned_by has_endpoint_slice backend_ref uses_claim bound_to uses_image attached_to mounts_volume assigned_to delegates_to on_success on_failure on_approval on_rejection approved_by produces".split(" "));
  const PROOFS=new Set(["dokumentiert","konfiguriert","beobachtet","unbekannt","abgeleitet"]);
  const ATTRIBUTE_KEYS=new Set("os betriebssystem kernel vcpu cpu ram ram_gib disk_gib gpu region anbieter provider namespace cluster image digest replicas port protokoll transport lizenz license frequenz zeitzone timezone cron durchsetzung hitl_stufe stufe status version dauer timeout modell kritikalitaet cpu_percent ram_used_gib disk_used_gib token_input token_output cost_eur measurement_kind observation_window driver".split(" "));
  const SECRET=/-----BEGIN|(?:password|passwd|secret|token|api[_-]?key|authorization|credential|passwort)\s*[:=]|(?:bearer\s+|sk-(?:proj-)?|gh[pousr]_|github_pat_|AKIA|xox[baprs]-)[A-Za-z0-9_\-]{8,}|[a-z][a-z0-9+.-]*:\/\/[^\s/]+@|https?:\/\/[^\s]+\?|[A-Za-z0-9_-]{40,}/i;
  function clean(value,limit=180){
    if(!["string","number","boolean"].includes(typeof value))return "";
    const s=String(value).trim();return SECRET.test(s)?"[redacted]":s.slice(0,limit);
  }
  function publicType(value){return TYPES.has(value)?value:"other"}
  function isSelected(settings,key){return (settings?.fields||[]).includes(key)}
  function project(source,settings={}){
    // Selection is explicit; never treat an omitted config as an all-object export.
    const selected=new Set(settings.ids||[]);
    const cfg=settings.objects||{};
    const sourceObjects=source.objects.filter(o=>selected.has(o.id));
    const ids=new Map(),snapshots=new Map(),types=new Map();
    const out={schema:SCHEMA,objects:[],edges:[],snapshots:[],findings:[],coverage:[],tables:[],warnings:[],bom:[]};
    for(const o of sourceObjects){
      const oid="object-"+(out.objects.length+1),t=publicType(o.type);
      ids.set(o.id,oid);
      if(!snapshots.has(o.snapshot))snapshots.set(o.snapshot,{id:"source-"+(snapshots.size+1),date:"",count:0});
      const snap=snapshots.get(o.snapshot);snap.count++;
      const n=(types.get(t)||0)+1;types.set(t,n);
      const c=Object.hasOwn(cfg,o.id)?cfg[o.id]:null;
      // Original object IDs, snapshot names, evidence, raw attributes, findings,
      // and original totals are NEVER copied into the shared document.
      const typeNames={plattform:"platform",dienst:"service",werkzeug:"tool",modell:"model",datenspeicher:"data store",datenbank:"database","workflow-schritt":"workflow step",ausloeser:"trigger",zeitplan:"schedule","container-laufzeit":"container runtime",paket:"package",rolle:"role",identitaet:"identity",netz:"network",netzwerk:"network",vertrauenszone:"trust zone"};
      const displayName=clean(c?.label||"",120)||(isSelected(c,"name")?clean(o.name,120):"")||(typeNames[t]||t)+" "+n;
      const attrs={};
      for(const key of c?.attributeKeys||[]){
        if(ATTRIBUTE_KEYS.has(key)&&Object.hasOwn(o.attributes||{},key))
          attrs[key]=clean(o.attributes[key],120);
      }
      out.objects.push({id:oid,local_id:oid,snapshot:snap.id,type:t,group:GROUPS.has(o.group)?o.group:"Other",
        name:displayName,version:isSelected(c,"version")?clean(o.version,80):"",
        status:isSelected(c,"status")?clean(o.status,50):"",purpose:isSelected(c,"purpose")?clean(o.purpose,240):"",
        location_hint:"",criticality:"",confidence:"",attributes:attrs,evidence:[],gap_count:0});
    }
    out.snapshots=[...snapshots.values()];
    // Relations are independently opt-in by index, as well as endpoint scope.
    // Unknown or excluded relationship indices cannot bypass object selection.
    const wanted=new Set(settings.edgeIndexes||[]);
    const seen=new Set();let boundary=false;
    for(const [index,e] of source.edges.entries()){
      if(!wanted.has(index))continue;
      let from=ids.get(e.source),to=ids.get(e.target);
      let type=RELS.has(e.type)?e.type:"unbekannt",proof=PROOFS.has(e.proof)?e.proof:"unbekannt";
      if(!from||!to){
        if(!settings.boundary||(!from&&!to))continue;
        // A single generic marker prevents leaking an excluded node's identity,
        // cardinality, type, timestamp, relationship kind or source.
        boundary=true;from=from||"boundary";to=to||"boundary";type="out-of-scope";proof="unbekannt";
      }
      const key=JSON.stringify([from,to,type,proof]);
      if(seen.has(key))continue;seen.add(key);
      out.edges.push({source:from,target:to,type,proof});
    }
    if(boundary){
      out.snapshots.push({id:"outside-scope",date:"",count:1});
      out.objects.push({id:"boundary",local_id:"boundary",snapshot:"outside-scope",type:"boundary",group:"Other",name:"Outside shared scope",version:"",status:"",purpose:"",location_hint:"",criticality:"",confidence:"",attributes:{},evidence:[],gap_count:0});
    }
    return out;
  }
  function presetIds(objects,preset){
    const typeGroups={
      infrastructure:new Set(["host","vm","server","node","cluster","kubernetes-cluster","namespace","container-laufzeit","container","workload","deployment","replicaset","statefulset","daemonset","pod","service","ingress","endpoint-slice","netz","netzwerk","volume","pvc","pv","plattform"]),
      agents:new Set(["plattform","agent","skill","skill-katalog","plugin","werkzeug","mcp-server","modell"]),
      workflows:new Set(["workflow","workflow-schritt","zeitplan","trigger","ausloeser","hitl","hitl-zustand","agent","rolle"])
    };
    if(!Object.hasOwn(typeGroups,preset))return [];
    return objects.filter(o=>typeGroups[preset].has(o.type)).map(o=>o.id);
  }
  function jsonForScript(value){return JSON.stringify(value).replace(/[<>&\u2028\u2029]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))}
  function htmlForShare(model,parts){
    if(model.schema!==SCHEMA)throw new Error("Expected a shared projection");
    // All parts must come from immutable, static application templates, not
    // rendered DOM. Only the newly projected model is serialized.
    const endScript="</"+"script>";
    return '<!doctype html><html lang="en">'+parts.head+'<body>'+parts.shell+
      '<script id="inventory-data" type="application/json">'+jsonForScript(model)+endScript+
      '<script id="share-core">'+parts.core+endScript+
      '<script id="explorer-runtime">'+parts.runtime+endScript+'</body></html>';
  }
  return {project,presetIds,htmlForShare,jsonForScript,SCHEMA};
});
