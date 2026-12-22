"""Opt-in container engine metadata; Docker and Podman, read-only CLI queries."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from .build import safe

MAX_OUTPUT = 12_000_000
MAX_ROWS = 20_000
BATCH = 32
ID = re.compile(r"(?:sha256:)?([a-f0-9]{64})")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,119}")
IMAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/@-]{0,119}")
STATES = {"created", "running", "paused", "restarting", "exited", "dead", "removing",
          "configured", "stopped", "stopping", "unknown", "initialized"}


def technical(value, pattern=NAME):
    return value if isinstance(value, str) and pattern.fullmatch(value) and safe(value, 120) == value and "://" not in value else None


def engine_id(value):
    match = ID.fullmatch(value) if isinstance(value, str) else None
    return match.group(1) if match else None


def object_id(kind, value):
    return kind + ":" + hashlib.sha256(value.encode()).hexdigest()[:24]


def columns(*fields):
    # JSON-escape scalar values so delimiters embedded in strings can't add records.
    return "\t".join("{{json ." + field + "}}" for field in fields)


def inspect_template(id_field):
    return (
        "{{$id := ." + id_field + "}}"
        "I\t{{json $id}}\t{{json .Image}}\t{{json .State.Status}}"
        "{{range $name, $network := .NetworkSettings.Networks}}"
        "\nN\t{{json $id}}\t{{json $name}}{{end}}"
        "{{range .Mounts}}{{if eq .Type \"volume\"}}"
        "\nV\t{{json $id}}\t{{json .Name}}{{end}}{{end}}"
    )


def run(prefix, args):
    try:
        proc = subprocess.run([*prefix, *args], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, check=False, timeout=20)
        if proc.returncode or len(proc.stdout) > MAX_OUTPUT:
            return None
        return proc.stdout.decode("utf-8")
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None


def records(output, tagged=False):
    if output is None:
        return []
    lines = output.splitlines()
    if len(lines) > MAX_ROWS:
        return []
    result = []
    for line in lines:
        parts = line.split("\t")
        try:
            if tagged:
                result.append([parts[0], *[json.loads(p) for p in parts[1:]]])
            else:
                result.append([json.loads(p) for p in parts])
        except (ValueError, RecursionError):
            continue
    return result


def connection(engine, context=None, local=False):
    if engine not in ("docker", "podman"):
        raise ValueError("Unsupported engine")
    if context is not None and (not context or context.startswith("-")):
        raise ValueError("Invalid engine context")
    if engine == "docker":
        if not context or local:
            raise ValueError("Docker requires an explicitly selected context")
        return ["docker", "--context", context]
    if bool(context) == bool(local):
        raise ValueError("Select exactly one Podman connection or local mode")
    return ["podman", "--connection", context] if context else ["podman", "--remote=false"]


def collect(alias, engine, context=None, local=False, host_source=None, max_containers=512):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", alias):
        raise ValueError("Invalid source alias")
    if host_source and not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", host_source):
        raise ValueError("Invalid host source alias")
    if not 1 <= max_containers <= 2000:
        raise ValueError("max-containers must be between 1 and 2000")
    prefix = connection(engine, context, local)
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    objects, catalog = {}, []

    def add(oid, typ, name, status="observed", attrs=None):
        objects[oid] = {"id": oid, "typ": typ, "name": name, "status": status, "attribute": attrs or {},
                        "beziehungen": [], "belege": [{"nachweis": "beobachtet", "zeitpunkt": stamp,
                        "quelle": engine + " selected metadata query"}], "luecken": []}

    def gap(src, message):
        if message not in objects[src]["luecken"]:
            objects[src]["luecken"].append(message)

    def edge(src, dst, kind, proof="beobachtet", target_source=None):
        if dst not in objects and not target_source:
            gap(src, "Referenced object not collected or accessible")
            return
        relation = {"art": kind, "ziel": dst, "nachweis": proof}
        if target_source:
            relation["ziel_snapshot"] = target_source
        if relation not in objects[src]["beziehungen"]:
            objects[src]["beziehungen"].append(relation)

    def listing(name, args):
        value = run(prefix, args)
        catalog.append({"katalog": engine + ":" + name, "status": "teilweise" if value is not None else "unbekannt"})
        if value is not None and len(value.splitlines()) > MAX_ROWS:
            catalog[-1]["status"] = "unbekannt"
            return None
        return value

    containers_raw = listing("containers", ["container", "ls", "--all", "--no-trunc", "--format", columns("ID", "Names")])
    if containers_raw is None:
        raise ValueError("No authorized container listing succeeded")
    add("engine", "container-laufzeit", "Docker" if engine == "docker" else "Podman")
    if host_source:
        edge("engine", "host", "located_on", "dokumentiert", host_source)

    containers = {}
    for rec in records(containers_raw):
        if len(rec) != 2:
            continue
        cid, name = engine_id(rec[0]), rec[1]
        if isinstance(name, list) and len(name) == 1:
            name = name[0]
        if cid and technical(name):
            containers[cid] = name
    if len(containers) > max_containers:
        catalog.append({"katalog": engine + ":container-limit", "status": "teilweise"})
    containers = dict(sorted(containers.items())[:max_containers])
    for cid, name in containers.items():
        key = object_id("container", cid)
        add(key, "container", name, "state unknown")
        edge(key, "engine", "enthalten_in")

    images = {}
    for rec in records(listing("images", ["image", "ls", "--no-trunc", "--format", columns("ID", "Repository", "Tag")])):
        if len(rec) != 3:
            continue
        iid, repo, tag = engine_id(rec[0]), technical(rec[1], IMAGE), technical(rec[2], IMAGE)
        if iid:
            images.setdefault(iid, set())
            if repo and tag:
                ref = technical(repo + ":" + tag, IMAGE)
                if ref:
                    images[iid].add(ref)
    for iid, refs in sorted(images.items()):
        key = object_id("image", iid)
        add(key, "image", sorted(refs)[0] if refs else "Untagged image " + iid[:12], "listed")
        edge(key, "engine", "enthalten_in")
    networks, volumes = {}, {}
    for rec in records(listing("networks", ["network", "ls", "--format", columns("ID", "Name", "Driver")])):
        if len(rec) != 3:
            continue
        nid, name, driver = rec
        if not isinstance(nid, str) or not re.fullmatch(r"[a-f0-9]{12,64}", nid) or not technical(name):
            continue
        key = object_id("network", nid)
        add(key, "netzwerk", name, "listed", {"driver": driver} if technical(driver) else {})
        edge(key, "engine", "enthalten_in")
        networks.setdefault(name, set()).add(key)
    for rec in records(listing("volumes", ["volume", "ls", "--format", columns("Name", "Driver")])):
        if len(rec) != 2 or not technical(rec[0]):
            continue
        name, driver = rec
        key = object_id("volume", name)
        add(key, "volume", name, "listed", {"driver": driver} if technical(driver) else {})
        edge(key, "engine", "enthalten_in")
        volumes[name] = key

    # Inspect only selected container IDs with an explicit field template.
    # No raw inspect output, env, labels, commands, host IPs, mount paths or volume options.
    cids = list(containers)
    for start in range(0, len(cids), BATCH):
        batch = cids[start:start + BATCH]
        result = listing("bindings", ["container", "inspect", "--format",
                         inspect_template("Id" if engine == "docker" else "ID"), *batch])
        # Engine releases differ in inspect template field casing. Retry only
        # the same fixed field selection with alternate ID casing.
        if result is None:
            result = listing("bindings-retry", ["container", "inspect", "--format",
                             inspect_template("ID" if engine == "docker" else "Id"), *batch])
        seen = set()
        for rec in records(result, tagged=True):
            if len(rec) < 3:
                continue
            tag, cid, *rest = rec
            cid = engine_id(cid)
            if cid not in batch:
                continue
            src = object_id("container", cid)
            if tag == "I" and len(rest) == 2:
                seen.add(cid)
                iid, state = engine_id(rest[0]), rest[1]
                if isinstance(state, str) and state.lower() in STATES:
                    objects[src]["status"] = state.lower()
                if iid:
                    edge(src, object_id("image", iid), "uses_image")
                else:
                    gap(src, "Image identity not available")
            elif tag == "N" and len(rest) == 1 and technical(rest[0]):
                targets = networks.get(rest[0], set())
                if len(targets) == 1:
                    edge(src, next(iter(targets)), "attached_to")
                else:
                    gap(src, "Network reference missing or ambiguous")
            elif tag == "V" and len(rest) == 1 and technical(rest[0]):
                if rest[0] in volumes:
                    edge(src, volumes[rest[0]], "mounts_volume", "konfiguriert")
                else:
                    gap(src, "Named volume not collected")
        for cid in set(batch) - seen:
            gap(object_id("container", cid), "Container inspection unavailable or incomplete")
    return {"schema": "KATASTER-1", "erhoben_am": stamp, "objekte": list(objects.values()),
            "catalog_status": catalog, "befunde": []}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--alias", required=True)
    p.add_argument("--engine", choices=("docker", "podman"), required=True)
    p.add_argument("--context", help="Explicit Docker context or Podman connection name")
    p.add_argument("--local", action="store_true", help="Explicit local Podman mode")
    p.add_argument("--host-source", help="Operator-declared matching Linux inventory source alias")
    p.add_argument("--max-containers", type=int, default=512)
    p.add_argument("--output", "-o", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        d = collect(a.alias, a.engine, a.context, a.local, a.host_source, a.max_containers)
        fd = os.open(a.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print(f"Collected {len(d['objekte'])} metadata objects; review coverage and content before sharing.")
    except (OSError, ValueError):
        print("Collection failed: check authorized engine selection and output path.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
