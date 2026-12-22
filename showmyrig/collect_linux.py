"""Small opt-in Linux metadata collector; read-only queries, no agent execution."""
from __future__ import annotations
import argparse, datetime, json, os, re, shutil, subprocess, sys
from pathlib import Path
from .build import safe

def safe_id(s): 
    # IDs are constructed exclusively from scope and public metadata names.
    return re.sub(r"[^a-zA-Z0-9_.@:-]","_",s)[:250]

def run(args,timeout=12):
    try:
        # Never pass the caller's full environment to these read-only commands.
        env={"PATH":"/usr/bin:/bin","LANG":"C","LC_ALL":"C","SYSTEMD_PAGER":"cat","SYSTEMD_COLORS":"0"}
        r=subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=False,env=env)
        return r.stdout if r.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired):return None

def collect(alias,packages=False,units=False):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}",alias):raise ValueError("Invalid source alias")
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
    objects=[];catalog=[]
    def add(id,type,name,attrs=None,relations=(),status="unbekannt",version="",source="local observation"):
        objects.append({"id":safe_id(id),"typ":type,"name":safe(name,120),"version":safe(version,80),"status":status,
            "attribute":{k:safe(v,120) for k,v in (attrs or {}).items()},"beziehungen":[{"art":a,"ziel":safe_id(b),"nachweis":p} for a,b,p in relations],
            "belege":[{"nachweis":"beobachtet","zeitpunkt":stamp,"quelle":source}],"luecken":[]})
    attr={"vcpu":os.cpu_count() or 0}
    try:
        for line in Path("/etc/os-release").read_text().splitlines():
            if line.startswith("PRETTY_NAME="):attr["os"]=line.split("=",1)[1].strip('"');break
    except OSError:pass
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):attr["ram_gib"]=round(int(line.split()[1])/1024**2,2);break
    except (OSError,ValueError,IndexError):pass
    try:attr["kernel"]=os.uname().release
    except AttributeError:pass
    add("host","host",alias,attr,status="beobachtet",source="Linux OS metadata")
    catalog.append({"katalog":"host-metadata","status":"teilweise"})
    if packages:
        # dpkg records installed package status; do not inspect package files.
        result=run(["/usr/bin/dpkg-query","-W","-f=${db:Status-Abbrev}\t${binary:Package}\t${Version}\n"])
        if result is not None:
            for line in result.splitlines():
                parts=line.split("\t")
                if len(parts)!=3 or not parts[0].startswith("ii") or not re.fullmatch(r"[a-zA-Z0-9+_.:-]+",parts[1]):continue
                _,name,version=parts
                add("pkg:"+name,"paket",name,relations=[("installed_on","host","konfiguriert")],status="installiert",version=version,source="dpkg installed package metadata")
        catalog.append({"katalog":"package-metadata","status":"teilweise" if result is not None else "unbekannt"})
    if units:
        # Unit-file metadata is distinct from active runtime units. No unit
        # contents, command lines or environments are collected.
        result=run(["/usr/bin/systemctl","list-unit-files","--type=service,timer","--no-pager","--no-legend","--plain"])
        if result is not None:
            for line in result.splitlines():
                parts=line.split()
                if len(parts)<2 or not re.fullmatch(r"[a-zA-Z0-9_.@:\\-]+\.(?:service|timer)",parts[0]):continue
                name,state=parts[:2]
                add("systemd-system:"+name,"dienst",name,relations=[("installed_on","host","konfiguriert")],status=state,source="systemd unit-file metadata")
        catalog.append({"katalog":"systemd-system","status":"teilweise" if result is not None else "unbekannt"})
    return {"schema":"KATASTER-1","erhoben_am":stamp,"objekte":objects,"catalog_status":catalog,"befunde":[]}
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--alias",required=True,help="Local alias; avoid real hostnames for sensitive environments")
    p.add_argument("--output","-o",required=True,type=Path)
    p.add_argument("--packages",action="store_true",help="Include Debian/Ubuntu installed package name and version")
    p.add_argument("--systemd",action="store_true",help="Include system-wide systemd unit-file names and enablement state")
    args=p.parse_args(argv)
    try:
        data=collect(args.alias,args.packages,args.systemd)
        # Exclusive file create, no symlink overwrite, restrictive permissions.
        fd=os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(data,f,ensure_ascii=False,indent=2)
        print(f"Collected {len(data['objekte'])} metadata objects into {args.output.name}; review before sharing.")
    except (OSError,ValueError) as exc:print(f"Error: {exc}",file=sys.stderr);return 1
    return 0
if __name__=="__main__":raise SystemExit(main())
