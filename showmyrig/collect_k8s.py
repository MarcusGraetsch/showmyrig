"""Read-only, explicitly scoped Kubernetes metadata and reference collector."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlsplit
from pathlib import Path

from .build import safe

RESOURCES = (
    ("namespaces", "namespace", False),
    ("nodes", "node", False),
    ("deployments.apps", "deployment", True),
    ("replicasets.apps", "replicaset", True),
    ("statefulsets.apps", "statefulset", True),
    ("daemonsets.apps", "daemonset", True),
    ("jobs.batch", "job", True),
    ("cronjobs.batch", "zeitplan", True),
    ("pods", "pod", True),
    ("services", "service", True),
    ("ingresses.networking.k8s.io", "ingress", True),
    ("endpointslices.discovery.k8s.io", "endpoint-slice", True),
    ("persistentvolumeclaims", "pvc", True),
    ("persistentvolumes", "pv", False),
    ("applications.argoproj.io", "gitops-application", True),
    ("appprojects.argoproj.io", "gitops-project", True),
    ("configmaps", "config-map", True),
    ("secrets", "secret", True),
    ("serviceaccounts", "service-account", True),
    ("roles.rbac.authorization.k8s.io", "role", True),
    ("rolebindings.rbac.authorization.k8s.io", "role-binding", True),
    ("clusterroles.rbac.authorization.k8s.io", "cluster-role", False),
    ("clusterrolebindings.rbac.authorization.k8s.io", "cluster-role-binding", False),
    ("customresourcedefinitions.apiextensions.k8s.io", "crd", False),
    ("storageclasses.storage.k8s.io", "storage-class", False),
    ("resourcequotas", "resource-quota", True),
    ("limitranges", "limit-range", True),
)
OWNERS = {
    ("apps/v1", "Deployment"): "deployments.apps",
    ("apps/v1", "ReplicaSet"): "replicasets.apps",
    ("apps/v1", "StatefulSet"): "statefulsets.apps",
    ("apps/v1", "DaemonSet"): "daemonsets.apps",
    ("batch/v1", "Job"): "jobs.batch",
    ("batch/v1", "CronJob"): "cronjobs.batch",
    ("v1", "Service"): "services",
}
NAME = re.compile(r"[a-z0-9][a-z0-9.-]{0,252}", re.I)
UID = re.compile(r"[a-fA-F0-9-]{8,64}")
MAX_OUTPUT = 12_000_000
MAX_ROWS = 100_000
MAX_OBJECTS = 50_000
MAX_REFERENCES = 250_000


def valid_name(value):
    return isinstance(value, str) and NAME.fullmatch(value) and safe(value, 253) == value


def valid_uid(value):
    return isinstance(value, str) and UID.fullmatch(value)


def repository_ref(value):
    """Return repository host/path without credentials or URL parameters."""
    if not isinstance(value, str) or len(value) > 2048:
        return None
    try:
        parsed = urlsplit(value.strip())
    except ValueError:
        return None
    if parsed.scheme not in ("http", "https", "ssh", "git") or not parsed.hostname:
        return None
    host = parsed.hostname.lower()
    path = parsed.path.rstrip("/")
    if not re.fullmatch(r"[a-z0-9.-]{1,253}", host) or not path:
        return None
    if any(ch.isspace() for ch in path) or "@" in path:
        return None
    return host + path


def oid(resource, namespace, name):
    return resource + ":" + namespace + ":" + name if namespace else resource + ":" + name


def field(expr):
    # Go %q escapes delimiters/control characters. JSON-compatible quoted
    # strings are accepted; Go-only escape sequences fail parsing closed.
    return '{{with ' + expr + '}}{{printf "%q" .}}{{else}}""{{end}}'


def template(resource):
    """Fixed templates emit only explicitly selected scalar metadata fields."""
    header = "{{range .items}}{{$n := .metadata.name}}{{$ns := .metadata.namespace}}"
    origin = field("$n") + "\t" + field("$ns")
    row = "O\t" + origin + "\t" + field(".metadata.uid")
    row += "\t" + (field(".spec.nodeName") if resource == "pods" else '""')
    row += "\t" + (field(".status.phase") if resource in ("pods", "persistentvolumeclaims", "persistentvolumes") else '""')
    row += "\t" + ('{{printf "%q" (printf "%v" .spec.replicas)}}' if resource in ("deployments.apps", "replicasets.apps", "statefulsets.apps") else '""') + "\n"
    if resource not in ("namespaces", "nodes", "persistentvolumes"):
        row += ("{{range .metadata.ownerReferences}}"
                "R\t" + origin + "\t" + "\t".join(field(x) for x in (".apiVersion", ".kind", ".name", ".uid")) + "\n{{end}}")
    if resource == "pods":
        row += ("{{range .spec.volumes}}{{with .persistentVolumeClaim}}"
                "C\t" + origin + "\t" + field(".claimName") + "\n{{end}}{{end}}")
    elif resource == "persistentvolumeclaims":
        row += "{{with .spec.volumeName}}V\t" + origin + "\t" + field(".") + "\n{{end}}"
    elif resource == "ingresses.networking.k8s.io":
        row += ("{{with .spec.defaultBackend}}{{with .service}}I\t" + origin + "\t" + field(".name") + "\n{{end}}{{end}}"
                "{{range .spec.rules}}{{with .http}}{{range .paths}}{{with .backend.service}}"
                "I\t" + origin + "\t" + field(".name") + "\n{{end}}{{end}}{{end}}{{end}}")
    elif resource == "endpointslices.discovery.k8s.io":
        row += ('{{with .metadata.labels}}{{with index . "kubernetes.io/service-name"}}'
                "S\t" + origin + "\t" + field(".") + "\n{{end}}{{end}}"
                "{{range .endpoints}}{{with .targetRef}}"
                "E\t" + origin + "\t" + "\t".join(field(x) for x in (".kind", ".namespace", ".name", ".uid")) + "\n{{end}}{{end}}")
    elif resource == "applications.argoproj.io":
        row += "G\t" + origin + "\t" + field(".spec.source.repoURL") + "\n"
        row += "{{range .spec.sources}}G\t" + origin + "\t" + field(".repoURL") + "\n{{end}}"
    elif resource == "appprojects.argoproj.io":
        row += "{{range .spec.sourceRepos}}G\t" + origin + "\t" + field(".") + "\n{{end}}"
    return header + row + "{{end}}"


def query(context, resource, namespaced, namespace=None):
    if resource not in {r[0] for r in RESOURCES}:
        raise ValueError("Unsupported resource")
    args = ["kubectl", "--context", context, "--request-timeout=15s", "get", resource]
    if namespaced:
        args += ["--namespace", namespace] if namespace else ["--all-namespaces"]
    elif resource == "namespaces" and namespace:
        args += ["--field-selector", "metadata.name=" + namespace]
    args += ["-o", "go-template=" + template(resource)]
    try:
        p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=22, check=False)
        if p.returncode != 0 or len(p.stdout) > MAX_OUTPUT:
            return None
        return p.stdout.decode("utf-8", errors="strict")
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None


def collect(alias, context, namespaces=(), cluster_resources=False):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", alias):
        raise ValueError("Invalid source alias")
    if not context or context.startswith("-"):
        raise ValueError("An explicit Kubernetes context is required")
    namespaces = list(dict.fromkeys(namespaces))
    if len(namespaces) > 10 or any(not valid_name(n) for n in namespaces):
        raise ValueError("Select up to ten valid namespaces")
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    objects, catalog, uids, refs = {}, [], {}, []
    accepted = 0
    capped = False

    def add(id, typ, name, attrs=None, status="observed"):
        objects[id] = {"id": id, "typ": typ, "name": name, "status": status, "attribute": attrs or {},
                       "beziehungen": [], "belege": [{"nachweis": "beobachtet", "zeitpunkt": stamp,
                       "quelle": "kubectl selected metadata query"}], "luecken": []}

    def gap(src, message):
        if src in objects and message not in objects[src]["luecken"]:
            objects[src]["luecken"].append(message)

    def edge(src, dst, kind, proof="konfiguriert"):
        if dst not in objects:
            gap(src, "Referenced object not collected or accessible")
            return False
        obj = objects[src]
        rel = {"art": kind, "ziel": dst, "nachweis": proof}
        if rel not in obj["beziehungen"]:
            obj["beziehungen"].append(rel)
        return True

    def repository(src, raw_url, relation):
        ref = repository_ref(raw_url)
        if not ref:
            gap(src, "Repository reference is missing or unsafe")
            return
        rid = "repositories:" + hashlib.sha256(ref.encode()).hexdigest()[:24]
        if rid not in objects:
            add(rid, "repository", ref, {"host": ref.split("/", 1)[0]})
        edge(src, rid, relation, "beobachtet")

    add("cluster", "kubernetes-cluster", alias)
    for resource, typ, namespaced in RESOURCES:
        if namespaces and not namespaced and resource != "namespaces" and not cluster_resources:
            catalog.append({"katalog": "k8s:" + resource, "status": "nicht ausgewählt"})
            continue
        scopes = namespaces if namespaces and (namespaced or resource == "namespaces") else [None]
        for ns in scopes:
            result = query(context, resource, namespaced, ns)
            catalog.append({"katalog": "k8s:" + resource, "status": "teilweise" if result is not None else "unbekannt"})
            if result is None:
                continue
            rows = result.splitlines()
            if len(rows) > MAX_ROWS:
                catalog[-1]["status"] = "unbekannt"
                continue
            accepted += 1
            for line in rows:
                if len(refs) >= MAX_REFERENCES:
                    capped = True
                    break
                parts = line.split("\t")
                if len(parts) < 3:
                    continue
                tag = parts[0]
                try:
                    decoded = [json.loads(p) for p in parts[1:]]
                except (ValueError, RecursionError):
                    continue
                if any(not isinstance(p, str) for p in decoded):
                    continue
                name, namespace, *rest = decoded
                if not valid_name(name) or (namespaced and not valid_name(namespace)):
                    continue
                if namespaced and ns and namespace != ns:
                    continue
                if not namespaced:
                    if namespace or (resource == "namespaces" and ns and name != ns):
                        continue
                current = oid(resource, namespace, name)
                if tag == "O" and len(rest) == 4:
                    uid, node, phase, replicas = rest
                    if not valid_uid(uid):
                        continue
                    if current in objects:
                        if uids.get(current) != uid:
                            # Fail closed for a name reused during collection.
                            uids[current] = None
                            gap(current, "Object identity changed during collection")
                        continue
                    if len(objects) >= MAX_OBJECTS:
                        capped = True
                        continue
                    attrs = {"namespace": namespace} if namespaced else {}
                    if typ in ("deployment", "replicaset", "statefulset") and replicas.isdecimal() and len(replicas) <= 8:
                        attrs["replicas"] = int(replicas)
                    status = phase if phase in ("Pending", "Running", "Succeeded", "Failed", "Unknown", "Bound", "Available", "Released", "Lost") else "observed"
                    add(current, typ, name, attrs, status)
                    uids[current] = uid
                    refs.append(("placement", current, namespace, node))
                elif tag in ("R", "C", "V", "I", "S", "E", "G"):
                    refs.append((tag, current, namespace, *rest))
    if not accepted:
        raise ValueError("No authorized Kubernetes metadata query succeeded")

    # Resolve explicit ownership UIDs before creating any reference edges.
    service_labels, service_owners, endpoint_refs = {}, {}, []
    for tag, src, ns, *rest in refs:
        if src not in objects or uids.get(src) is None:
            continue
        if tag == "placement":
            edge(src, oid("namespaces", "", ns) if ns else "cluster", "enthalten_in")
            if objects[src]["typ"] == "pod" and rest and valid_name(rest[0]):
                node = oid("nodes", "", rest[0])
                if namespaces and not cluster_resources:
                    gap(src, "Node metadata not selected")
                else:
                    edge(src, node, "läuft_auf", "beobachtet")
        elif tag == "R" and len(rest) == 4:
            api, kind, name, uid = rest
            resource = OWNERS.get((api, kind))
            if not resource or not valid_name(name) or not valid_uid(uid):
                gap(src, "Unsupported or incomplete owner reference")
                continue
            dst = oid(resource, ns, name)
            if objects[src]["typ"] == "endpoint-slice" and kind == "Service":
                service_owners.setdefault(src, []).append((dst, uid))
            if uids.get(dst) == uid:
                edge(src, dst, "owned_by")
            else:
                gap(src, "Owner UID not matched to collected object")
        elif tag in ("C", "V", "I") and len(rest) == 1 and valid_name(rest[0]):
            destinations = {
                "C": ("persistentvolumeclaims", ns, "uses_claim", "pod"),
                "V": ("persistentvolumes", "", "bound_to", "pvc"),
                "I": ("services", ns, "backend_ref", "ingress"),
            }
            resource, target_ns, name, expected = destinations[tag]
            if objects[src]["typ"] == expected:
                edge(src, oid(resource, target_ns, rest[0]), name)
        elif tag == "S" and objects[src]["typ"] == "endpoint-slice" and len(rest) == 1 and valid_name(rest[0]):
            service_labels.setdefault(src, set()).add(oid("services", ns, rest[0]))
        elif tag == "E" and objects[src]["typ"] == "endpoint-slice" and len(rest) == 4:
            endpoint_refs.append((src, ns, *rest))
        elif tag == "G" and len(rest) == 1:
            relation = "configured_from" if objects[src]["typ"] == "gitops-application" else "allows_repository"
            repository(src, rest[0], relation)
    slice_services = {}
    for src, names in service_labels.items():
        if len(names) != 1:
            gap(src, "Ambiguous service-name reference")
            continue
        svc = next(iter(names))
        owners = service_owners.get(src, [])
        if owners and any(dst != svc or uids.get(dst) != uid for dst, uid in owners):
            gap(src, "EndpointSlice service label and owner UID disagree")
            continue
        if svc in objects and uids.get(svc) is not None:
            edge(svc, src, "has_endpoint_slice")
            slice_services[src] = svc
        else:
            gap(src, "Referenced Service not collected")
    for src, ns, kind, target_ns, name, uid in endpoint_refs:
        if kind != "Pod" or target_ns != ns or not valid_name(name) or not valid_uid(uid):
            gap(src, "Endpoint has no verified same-namespace Pod reference")
            continue
        dst = oid("pods", target_ns, name)
        if uids.get(dst) != uid:
            gap(src, "Endpoint Pod UID not matched")
            continue
        edge(src, dst, "backend_ref")
        if src in slice_services:
            edge(slice_services[src], dst, "backend_ref")
    if capped:
        catalog.append({"katalog": "k8s:collection-limit", "status": "teilweise"})
    # Never emit references to unstable identities.
    unstable = {k for k, v in uids.items() if v is None}
    for obj in objects.values():
        obj["beziehungen"] = [r for r in obj["beziehungen"] if r["ziel"] not in unstable]
    return {"schema": "KATASTER-1", "erhoben_am": stamp, "objekte": list(objects.values()),
            "catalog_status": catalog, "befunde": []}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--alias", required=True)
    p.add_argument("--context", required=True, help="Explicit authorized kubectl context")
    p.add_argument("--namespace", action="append", default=[], help="Select up to ten namespaces; default all namespaces")
    p.add_argument("--cluster-resources", action="store_true", help="Include cluster-wide node/PV metadata even with selected namespaces")
    p.add_argument("--output", "-o", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        d = collect(a.alias, a.context, a.namespace, a.cluster_resources)
        fd = os.open(a.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print(f"Collected {len(d['objekte'])} metadata objects; review coverage and content before sharing.")
    except (OSError, ValueError):
        print("Collection failed: check authorized context, scope, and output path.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
