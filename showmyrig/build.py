"""Generate an offline, read-only architecture explorer from KATASTER snapshots."""
from __future__ import annotations
import argparse, csv, hashlib, json, os, re, sys, tempfile
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).parent
KINDS={
 "vm":"Infrastructure","host":"Infrastructure","server":"Infrastructure","node":"Infrastructure",
 "cluster":"Infrastructure","kubernetes-cluster":"Infrastructure","namespace":"Infrastructure","netz":"Infrastructure","netzwerk":"Infrastructure","vertrauenszone":"Infrastructure",
 "container-laufzeit":"Runtime","container":"Runtime","workload":"Runtime","pod":"Runtime","deployment":"Runtime","dienst":"Runtime","service":"Runtime","prozess":"Runtime","paket":"Runtime","software":"Runtime","image":"Runtime","operator":"Runtime","ingress":"Runtime","replicaset":"Runtime","statefulset":"Runtime","daemonset":"Runtime","job":"Runtime","endpoint-slice":"Runtime","gitops-application":"Runtime","gitops-project":"Governance","service-account":"Governance","role":"Governance","role-binding":"Governance","cluster-role":"Governance","cluster-role-binding":"Governance","crd":"Runtime","storage-class":"Data & external","resource-quota":"Governance","limit-range":"Governance","dashboard":"Data & external","board":"Workflows","website":"Runtime","cost-analysis":"Data & external","workflow-engine":"Workflows","git-service":"Repositories","identity-provider":"Governance","connector":"Capabilities","agent-platform":"Agents",
 "plattform":"Agents","agent":"Agents","skill":"Capabilities","skill-katalog":"Capabilities","plugin":"Capabilities","werkzeug":"Capabilities","mcp-server":"Capabilities","modell":"Capabilities",
 "volume":"Data & external","pvc":"Data & external","pv":"Data & external","datenspeicher":"Data & external","memory":"Data & external","datenbank":"Data & external","externer-dienst":"Data & external","api":"Data & external","config-map":"Data & external","secret":"Data & external",
 "workflow":"Workflows","workflow-schritt":"Workflows","ausloeser":"Workflows","zeitplan":"Workflows","trigger":"Workflows",
 "repository":"Repositories","pipeline":"Repositories","artefakt":"Repositories",
 "rolle":"Governance","identitaet":"Governance","hitl":"Governance","hitl-zustand":"Governance","guardrail":"Governance","befund":"Governance",
}
ALIASES={"platform":"plattform","host-vm":"vm","model":"modell","tool":"werkzeug","mcp":"mcp-server","database":"datenbank","storage":"datenspeicher","external-service":"externer-dienst","schedule":"zeitplan","trigger":"ausloeser","role":"rolle","identity":"identitaet","agent-platform":"plattform","k8s-cluster":"kubernetes-cluster","k8s-namespace":"namespace","k8s-workload":"workload","workflow-step":"workflow-schritt","auslöser":"ausloeser","identität":"identitaet"}
PROOFS={"dokumentiert","konfiguriert","beobachtet","unbekannt","abgeleitet"}
RELATIONS={"läuft_auf","laeuft_auf","nutzt","startet","übergibt_an","uebergibt_an","liest","schreibt","authentisiert_mit","erzeugt_aus","beschrieben_in","freigegeben_durch","geschützt_durch","geschuetzt_durch","enthaelt","enthält","enthalten_in","depends_on","verbindet_mit","deployed_on","installed_on","runs_on","uses","contains","triggers","handoff","reads","writes","configured_model","allows_skill","registered_with","configured_for","configured_skill","located_on","configured_in","configured_from","allows_repository","owned_by","has_endpoint_slice","backend_ref","uses_claim","bound_to","uses_image","attached_to","mounts_volume","assigned_to","delegates_to","on_success","on_failure","on_approval","on_rejection","approved_by","produces"}
# Only allow reviewed technical metadata fields, never arbitrary config/env/logs.
ATTRS={"os","betriebssystem","kernel","vcpu","cpu","ram","ram_gib","disk_gib","gpu","region","anbieter","provider","host","namespace","cluster","image","digest","replicas","port","protokoll","transport","lizenz","license","frequenz","zeitzone","timezone","cron","durchsetzung","hitl_stufe","stufe","status","version","dauer","timeout","modell","kritikalitaet","cpu_percent","ram_used_gib","disk_used_gib","token_input","token_output","cost_eur","measurement_kind","observation_window","driver"}
SENSITIVE=re.compile(r"(?i)(?:-----BEGIN|(?:password|passwd|secret|token|api[_-]?key|authorization|credential|passwort|zugangsschl[üu]ssel)\s*[:=]|(?:bearer\s+|sk-(?:proj-)?|gh[pousr]_|github_pat_|AKIA|xox[baprs]-)[A-Za-z0-9_\-]{8,}|[a-z][a-z0-9+.-]*://[^\s/]+@|https?://[^\s]+\?|[A-Za-z0-9_\-]{40,})")
MAX=200_000
def safe(v,limit=180):
    if not isinstance(v,(str,int,float,bool)): return ""
    s=str(v).strip()
    if SENSITIVE.search(s): return "[redacted]"
    return s[:limit]
def kind(v):
    s=safe(v,80).lower().replace("_","-")
    return ALIASES.get(s,s)
def proof(v): return v if isinstance(v,str) and v in PROOFS else "unbekannt"
def opaque(v): return hashlib.sha256(v.encode()).hexdigest()[:20]
def read_json(p):
    if p.stat().st_size>100_000_000: raise ValueError(f"{p.name}: input too large")
    return json.loads(p.read_text(encoding="utf-8-sig"))
def read_csv(p):
    if not p.is_file(): return None
    if p.stat().st_size>20_000_000: raise ValueError(f"{p.name}: input too large")
    with p.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))

def normalize(sources):
    result={"schema":"explorer-1","snapshots":[],"objects":[],"edges":[],"findings":[],"coverage":[],"tables":[],"warnings":[],"bom":[]}
    lookup={}; raw_objects=[]; edge_keys=set()
    for alias,path in sources:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}",alias): raise ValueError("Invalid source alias")
        p=path/"inventar.json" if path.is_dir() else path
        raw=read_json(p)
        if not isinstance(raw,dict): raise ValueError("Expected inventory object")
        items=raw.get("objekte",raw.get("objects"))
        if not isinstance(items,list): raise ValueError(f"{alias}: missing objekte/objects array")
        if len(items)>MAX: raise ValueError("Too many objects")
        stamp=safe(raw.get("erhoben_am",raw.get("collected_at","")),50)
        # Snapshot identifier is explicitly chosen by operator; no automatic merging by hostname.
        result["snapshots"].append({"id":alias,"date":stamp,"count":len(items)})
        occurrences=Counter(o.get("id") for o in items if isinstance(o,dict) and isinstance(o.get("id"),str))
        seen=Counter()
        for o in items:
            if not isinstance(o,dict) or not isinstance(o.get("id"),str) or not o["id"]: raise ValueError(f"{alias}: object without ID")
            lid=o["id"]; key=(alias,lid)
            seen[lid]+=1
            if occurrences[lid]>1 and seen[lid]==1:
                result["warnings"].append({"snapshot":alias,"reason":"duplicate inventory ID; records kept separate, references ambiguous","target":safe(lid,120)})
            # A duplicate ordinal is a display identity, not a persistent canonical ID.
            uid=alias+":"+opaque(lid)+(f":{seen[lid]}" if occurrences[lid]>1 else "")
            lookup.setdefault(key,[]).append(uid)
            t=kind(o.get("typ",o.get("type","unbekannt")))
            attrs=o.get("attribute",o.get("attributes",{})); attrs=attrs if isinstance(attrs,dict) else {}
            attrs_clean={k:safe(v,120) for k,v in attrs.items() if k in ATTRS and isinstance(v,(str,int,float,bool))}
            evidence=o.get("belege",o.get("evidence",[])); evidence=evidence if isinstance(evidence,list) else []
            ev=[{"kind":proof(e.get("nachweis",e.get("kind"))),"date":safe(e.get("zeitpunkt",e.get("date","")),50),
                 "reference":f"Inventarobjekt {safe(lid,120)} · Beleg {i+1}"} for i,e in enumerate(evidence) if isinstance(e,dict)]
            gaps=o.get("luecken",[]); gaps=gaps if isinstance(gaps,list) else []
            loc=o.get("ort","")
            unit_scope=("systemd user unit" if isinstance(loc,str) and "/systemd/user/" in loc else "systemd system unit" if isinstance(loc,str) and "/systemd/system/" in loc else "")
            entry={"id":uid,"local_id":safe(lid,120)+(f" (record {seen[lid]}/{occurrences[lid]})" if occurrences[lid]>1 else ""),"location_hint":unit_scope,"snapshot":alias,"type":t,"group":KINDS.get(t,"Other"),
                "name":safe(o.get("name",t),120) or t,"version":safe(o.get("version","unbekannt"),80),
                "status":safe(o.get("status","unbekannt"),50),"purpose":safe(o.get("zweck",""),240),
                "criticality":safe(o.get("kritikalitaet",""),40),"confidence":safe(o.get("vertrauen","unbekannt"),30),
                "attributes":attrs_clean,"evidence":ev,"gap_count":len(gaps)}
            result["objects"].append(entry);raw_objects.append((alias,uid,o))
        for b in raw.get("befunde",[]):
            if isinstance(b,dict):
                result["findings"].append({"snapshot":alias,"id":safe(b.get("id",""),50),"severity":safe(b.get("schweregrad","unbekannt"),30),
                "title":safe(b.get("titel",""),180),"action":safe(b.get("massnahme",""),240)})
        for c in raw.get("catalog_status",[]):
            if isinstance(c,dict): result["coverage"].append({"snapshot":alias,"code":safe(c.get("katalog",""),20),"status":safe(c.get("status","unbekannt"),40)})
        # Count supplemental records rather than silently treating an empty CSV as evidence.
        for table in ("plattformen","agenten","skills","workflows","repos","hitl","guardrails","abweichungen","massnahmen"):
            rows=read_csv(p.parent/"tabellen"/(table+".csv"))
            result["tables"].append({"snapshot":alias,"name":table,"count":len(rows) if rows is not None else None})
        for name in ("sbom","ai-bom"):
            file=p.parent/"bom"/(name+".cdx.json")
            if file.is_file():
                bom=read_json(file)
                for component in bom.get("components",[]):
                    if isinstance(component,dict):
                        result["bom"].append({"snapshot":alias,"kind":name,"name":safe(component.get("name",""),120),"version":safe(component.get("version","unbekannt"),80),"type":safe(component.get("type",""),40)})
    for alias,uid,o in raw_objects:
        for r in o.get("beziehungen",o.get("relationships",[])) or []:
            if not isinstance(r,dict): continue
            target=r.get("ziel",r.get("target")); dest_alias=r.get("ziel_snapshot",r.get("target_snapshot",alias))
            if not isinstance(target,str) or not isinstance(dest_alias,str): result["warnings"].append({"snapshot":alias,"reason":"invalid relationship target"});continue
            targets=lookup.get((dest_alias,target),[])
            if len(targets)>1:
                result["warnings"].append({"snapshot":alias,"reason":"ambiguous relationship target","source":uid,"target":safe(target,120)});continue
            dest=targets[0] if targets else None
            if not dest:
                result["warnings"].append({"snapshot":alias,"reason":"unresolved relationship", "source":uid,"target":safe(target,120)});continue
            art=safe(r.get("art",r.get("type","unbekannt")),50)
            if art not in RELATIONS: art="unbekannt"
            pr=proof(r.get("nachweis",r.get("proof")))
            k=(uid,dest,art,pr)
            if k not in edge_keys: result["edges"].append({"source":uid,"target":dest,"type":art,"proof":pr});edge_keys.add(k)
    return result

def load_shared(path):
    """Import only the documented share schema, reconstructing an allowlisted model."""
    raw=read_json(path)
    if not isinstance(raw,dict) or raw.get("schema")!="showmyrig-share-1":
        raise ValueError("Not a ShowMyRig share document")
    keys={"schema","objects","edges","snapshots","findings","coverage","tables","warnings","bom"}
    if set(raw)!=keys: raise ValueError("Unexpected shared document fields")
    if any(raw[k]!=[] for k in ("findings","coverage","tables","warnings","bom")):
        raise ValueError("Supplemental private records are not allowed in shared documents")
    if not all(isinstance(raw[k],list) for k in ("objects","edges","snapshots")) or len(raw["objects"])>MAX:
        raise ValueError("Invalid shared document lists")
    out={"schema":"showmyrig-share-1","objects":[],"edges":[],"snapshots":[],"findings":[],"coverage":[],"tables":[],"warnings":[],"bom":[]}
    ids=set(); sources={}
    for o in raw["objects"]:
        if not isinstance(o,dict): raise ValueError("Invalid shared object")
        fields={"id","local_id","snapshot","type","group","name","version","status","purpose","location_hint","criticality","confidence","attributes","evidence","gap_count"}
        if set(o)!=fields: raise ValueError("Unexpected object field")
        oid=o["id"]; sid=o["snapshot"]
        if not isinstance(oid,str) or not re.fullmatch(r"object-[1-9][0-9]*|boundary",oid) or oid in ids or o["local_id"]!=oid:
            raise ValueError("Invalid shared object identity")
        if not isinstance(sid,str) or not re.fullmatch(r"source-[1-9][0-9]*|outside-scope",sid) or ((oid=="boundary")!=(sid=="outside-scope")):
            raise ValueError("Invalid shared source")
        if o["evidence"]!=[] or o["gap_count"]!=0 or any(o[k]!="" for k in ("location_hint","criticality","confidence")):
            raise ValueError("Private evidence or metadata in share")
        attrs=o["attributes"]
        if not isinstance(attrs,dict) or any(k not in ATTRS or not isinstance(v,str) for k,v in attrs.items()):
            raise ValueError("Invalid shared attributes")
        if not all(isinstance(o[k],str) for k in ("type","group","name","version","status","purpose")):
            raise ValueError("Invalid shared strings")
        typ=o["type"] if o["type"] in KINDS or o["type"] in ("boundary","other") else "other"
        group=o["group"] if o["group"] in set(KINDS.values())|{"Other"} else "Other"
        if oid=="boundary" and (typ!="boundary" or o["name"]!="Outside shared scope" or attrs or any(o[k] for k in ("version","status","purpose"))):
            raise ValueError("Unexpected boundary metadata")
        ids.add(oid);sources[sid]=sources.get(sid,0)+1
        out["objects"].append({"id":oid,"local_id":oid,"snapshot":sid,"type":typ,"group":group,
            "name":safe(o["name"],120),"version":safe(o["version"],80),"status":safe(o["status"],50),"purpose":safe(o["purpose"],240),
            "location_hint":"","criticality":"","confidence":"","attributes":{k:safe(v,120) for k,v in attrs.items()},"evidence":[],"gap_count":0})
    declared={}
    for s in raw["snapshots"]:
        if not isinstance(s,dict) or set(s)!={"id","date","count"} or not isinstance(s["id"],str) or s["id"] in declared or s["date"]!="" or type(s["count"]) is not int:
            raise ValueError("Invalid shared snapshot")
        declared[s["id"]]=s["count"]
    if declared!=sources: raise ValueError("Shared snapshot counts do not match selection")
    out["snapshots"]=[{"id":k,"date":"","count":v} for k,v in sources.items()]
    for e in raw["edges"]:
        if not isinstance(e,dict) or set(e)!={"source","target","type","proof"} or not all(isinstance(x,str) for x in e.values()) or e["source"] not in ids or e["target"] not in ids:
            raise ValueError("Invalid shared relationship")
        if "boundary" in (e["source"],e["target"]) and (e["type"]!="out-of-scope" or e["proof"]!="unbekannt"):
            raise ValueError("Boundary relationships must be anonymous")
        out["edges"].append({"source":e["source"],"target":e["target"],"type":e["type"] if e["type"] in RELATIONS|{"out-of-scope"} else "unbekannt","proof":proof(e["proof"])})
    return out

def render(data):
    payload=json.dumps(data,ensure_ascii=True,separators=(",",":"),allow_nan=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    tpl=(ROOT/"template.html").read_text()
    return tpl.replace("/*__DATA__*/",payload,1).replace("/*__SHARE_CORE__*/",(ROOT/"share-core.js").read_text(),1).replace("/*__SHARE_UI__*/",(ROOT/"share-ui.js").read_text(),1).replace("/*__WORKFLOW_CORE__*/",(ROOT/"workflow-core.js").read_text(),1)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",action="append",metavar="ALIAS=PATH",help="Repeat for each host/cluster snapshot. Input is never changed.")
    p.add_argument("--shared",type=Path,help="Render an existing shared JSON document")
    p.add_argument("--output","-o",type=Path,required=True,help="New HTML report path")
    p.add_argument("--force",action="store_true",help="Replace an existing report")
    a=p.parse_args(argv)
    try:
        if bool(a.source)==bool(a.shared): raise ValueError("Choose --source (repeatable) or --shared.")
        sources=[(x.split("=",1)[0],Path(x.split("=",1)[1])) for x in (a.source or [])]
        if len({x[0] for x in sources})!=len(sources): raise ValueError("Duplicate source alias")
        dest=a.output.resolve()
        for _,path in sources:
            if path.resolve()==dest or (path.is_dir() and (path/"inventar.json").resolve()==dest): raise ValueError("Cannot overwrite inventory")
        if a.shared and dest==a.shared.resolve(): raise ValueError("Cannot overwrite shared input")
        if dest.exists() and not a.force: raise ValueError("Output already exists; choose a different path or --force")
        data=normalize(sources) if sources else load_shared(a.shared)
        html=render(data)
        dest.parent.mkdir(parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix=".showmyrig-",suffix=".html",dir=dest.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f: f.write(html)
            if a.force: os.replace(tmp,dest)
            else: os.link(tmp,dest);os.unlink(tmp)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        print(f"Generated {dest.name}: {len(data['objects'])} objects, {len(data['edges'])} relationships, {len(data['warnings'])} warnings.")
        print("Review before sharing: technical names and topology can be sensitive. No automatic publication.")
    except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:
        print(f"Error: {exc}",file=sys.stderr);return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
