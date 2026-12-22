"""Opt-in Kubernetes metadata adapter. Uses only named read-only kubectl get queries."""
from __future__ import annotations
import argparse, datetime, json, os, re, subprocess, sys
from pathlib import Path
from .build import safe

RESOURCES=(("namespaces","namespace",False),("nodes","node",False),
           ("deployments.apps","deployment",True),("statefulsets.apps","workload",True),
           ("daemonsets.apps","workload",True),("jobs.batch","workload",True),
           ("cronjobs.batch","zeitplan",True),("pods","pod",True),
           ("services","service",True),("ingresses.networking.k8s.io","ingress",True))
NAME=re.compile(r"[a-z0-9][a-z0-9.-]{0,252}",re.I)

def query(context,resource,namespaced):
    # No raw JSON dumps, describe/logs, Secrets or ConfigMaps. Authentication is
    # handled by kubectl in its own process. Discard stderr and never log context.
    args=["kubectl","--context",context,"--request-timeout=15s","get",resource]
    if namespaced:args.append("--all-namespaces")
    args+=["--no-headers","-o","custom-columns=NAME:.metadata.name,NS:.metadata.namespace,NODE:.spec.nodeName"]
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=22,check=False)
        return p.stdout if p.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired):return None

def collect(alias,context):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}",alias):raise ValueError("Invalid source alias")
    if not context or context.startswith("-"):raise ValueError("An explicit Kubernetes context is required")
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();objects=[];catalog=[]
    def add(id,typ,name,rel=(),attrs=None):
        objects.append({"id":id,"typ":typ,"name":safe(name,120),"status":"beobachtet","attribute":attrs or {},
            "beziehungen":[{"art":a,"ziel":b,"nachweis":"konfiguriert"} for a,b in rel],
            "belege":[{"nachweis":"beobachtet","zeitpunkt":stamp,"quelle":"kubectl metadata field query"}],"luecken":[]})
    add("cluster","kubernetes-cluster",alias)
    pending=[]
    for resource,typ,namespaced in RESOURCES:
        result=query(context,resource,namespaced)
        catalog.append({"katalog":"k8s:"+resource,"status":"teilweise" if result is not None else "unbekannt"})
        if result is None:continue
        for line in result.splitlines():
            parts=line.split()
            if len(parts)!=3:continue
            name,ns,node=parts
            if not NAME.fullmatch(name) or (namespaced and not NAME.fullmatch(ns)):continue
            id=resource+":"+ns+":"+name if namespaced else resource+":"+name
            rel=[("enthalten_in","cluster")] if not namespaced else [("enthalten_in","namespaces:"+ns)]
            if typ=="pod" and NAME.fullmatch(node):rel.append(("läuft_auf","nodes:"+node))
            # namespace and pod node binding are API-supplied values, not guesses.
            pending.append((id,typ,name,rel,{"namespace":safe(ns,120)} if namespaced else {}))
    if not any(x["status"]=="teilweise" for x in catalog):
        raise ValueError("No authorized Kubernetes metadata query succeeded")
    known={"cluster"}|{x[0] for x in pending}
    for id,typ,name,rel,attrs in pending:
        add(id,typ,name,[(a,b) for a,b in rel if b in known],attrs)
        if any(b not in known for _,b in rel):objects[-1]["luecken"].append("Referenced namespace/node not included or not accessible")
    return {"schema":"KATASTER-1","erhoben_am":stamp,"objekte":objects,"catalog_status":catalog,"befunde":[]}
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--alias",required=True);p.add_argument("--context",required=True,help="Explicit authorized kubectl context")
    p.add_argument("--output","-o",required=True,type=Path)
    a=p.parse_args(argv)
    try:
        d=collect(a.alias,a.context)
        fd=os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(d,f,ensure_ascii=False,indent=2)
        print(f"Collected {len(d['objekte'])} metadata objects into {a.output.name}; review before sharing.")
    except (OSError,ValueError) as e:print(f"Error: {e}",file=sys.stderr);return 1
    return 0
if __name__=="__main__":raise SystemExit(main())
