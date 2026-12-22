"""Generate fictional inventories. No data from a real installation."""
import json
from pathlib import Path
BASE=Path(__file__).parent
DATE="2026-12-01T10:00:00+01:00"
def o(id,type,name,attrs=None,rels=(),purpose="",version="unbekannt",status="konfiguriert"):
    return {"id":id,"typ":type,"name":name,"zweck":purpose,"version":version,"status":status,"attribute":attrs or {},"beziehungen":[{"art":a,"ziel":b,"nachweis":"konfiguriert",**({"ziel_snapshot":c[0]} if c else {})} for a,b,*c in rels],"belege":[{"nachweis":"konfiguriert","zeitpunkt":DATE,"quelle":"synthetic example"}],"vertrauen":"mittel","luecken":[]}
def save(name,objects):
    (BASE/(name+".json")).write_text(json.dumps({"schema":"KATASTER-1","erhoben_am":DATE,"objekte":objects,"catalog_status":[{"katalog":c,"status":s} for c,s in [("A1","erfasst"),("A6","erfasst"),("C2","erfasst"),("C3","teilweise"),("C7","teilweise"),("D2","nicht anwendbar"),("E1","unbekannt")]],"befunde":[]},ensure_ascii=False,indent=2))
save("demo-vm",[
o("host","vm","Example VPS",{"betriebssystem":"Ubuntu","vcpu":8,"ram_gib":24},status="beobachtet"),
o("docker","container-laufzeit","Docker Engine",rels=[("läuft_auf","host")],version="28.0"),
o("platform","plattform","Hermes Agent",rels=[("läuft_auf","host")],purpose="Coordinates research tasks"),
o("openclaw","plattform","OpenClaw",rels=[("läuft_auf","host")]),
o("researcher","agent","Research agent",rels=[("läuft_auf","platform"),("nutzt","web-skill"),("nutzt","model"),("schreibt","store","demo-k8s"),("configured_model","model"),("allows_skill","web-skill"),("delegates_to","reviewer")]),
o("reviewer","agent","Review agent",rels=[("läuft_auf","openclaw"),("nutzt","review-skill"),("allows_skill","review-skill")]),
o("web-skill","skill","Source discovery",rels=[("nutzt","search-tool")]),
o("review-skill","skill","Evidence review"),
o("search-tool","mcp-server","Search MCP",{"transport":"stdio"}),
o("model","modell","Example hosted model",{"anbieter":"Fictional provider"}),
o("plugin","plugin","Report formatter",rels=[("läuft_auf","platform")]),
o("schedule","zeitplan","Weekly timer",{"cron":"0 9 * * 1","zeitzone":"Europe/Berlin"},[("startet","workflow")]),
o("workflow","workflow","Weekly research brief",rels=[("startet","step1"),("configured_for","researcher"),("configured_skill","web-skill")]),
o("step1","workflow-schritt","Collect sources",rels=[("nutzt","researcher"),("übergibt_an","step2")]),
o("step2","workflow-schritt","Review draft",rels=[("nutzt","reviewer"),("übergibt_an","approval")]),
o("approval","hitl","Approve publication",{"stufe":"freigeben"},[("on_approval","step3"),("on_rejection","revision"),("approved_by","editor")]),
o("step3","workflow-schritt","Archive approved brief",rels=[("schreibt","store","demo-k8s"),("produces","report")]),
o("revision","workflow-schritt","Request revision",rels=[("configured_for","researcher")]),
o("editor","rolle","Human editor"),
o("report","artefakt","Published research brief"),
o("agent-container","container","Agent gateway",rels=[("enthalten_in","docker"),("uses_image","gateway-image"),("attached_to","agent-net"),("mounts_volume","agent-volume")],status="running"),
o("gateway-image","image","example/gateway:1.0",rels=[("enthalten_in","docker")]),
o("agent-net","netzwerk","Agent bridge",{"driver":"bridge"},[("enthalten_in","docker")]),
o("agent-volume","volume","Workspace volume",{"driver":"local"},[("enthalten_in","docker")]),
o("repo","repository","Research workspace",rels=[("erzeugt_aus","platform")]),
o("guard","guardrail","Human publication gate",{"durchsetzung":"technisch erzwungen"},[("geschützt_durch","approval")]),
])
save("demo-k8s",[
o("cluster","kubernetes-cluster","Example Kubernetes",{"region":"EU"}),
o("node","node","Worker pool",rels=[("läuft_auf","cluster")]),
o("ns","namespace","knowledge",rels=[("läuft_auf","cluster")]),
o("deployment","deployment","Knowledge API",{"replicas":2},[("läuft_auf","ns"),("nutzt","store")]),
o("store","datenspeicher","Knowledge database",rels=[("läuft_auf","ns")]),
o("service","service","Knowledge service",{"port":8080},[("has_endpoint_slice","slice"),("backend_ref","pod")]),
o("replicaset","replicaset","Knowledge ReplicaSet",{"replicas":2},[("owned_by","deployment"),("enthalten_in","ns")]),
o("pod","pod","Knowledge API pod",rels=[("owned_by","replicaset"),("läuft_auf","node"),("enthalten_in","ns"),("uses_claim","claim")],status="Running"),
o("ingress","ingress","Knowledge ingress",rels=[("backend_ref","service"),("enthalten_in","ns")]),
o("slice","endpoint-slice","Knowledge endpoints",rels=[("backend_ref","pod"),("owned_by","service"),("enthalten_in","ns")]),
o("claim","pvc","Knowledge disk claim",rels=[("bound_to","pv"),("enthalten_in","ns")],status="Bound"),
o("pv","pv","Knowledge disk",rels=[("enthalten_in","cluster")],status="Bound"),
o("repo","repository","Knowledge platform",rels=[("erzeugt_aus","deployment")])
])
