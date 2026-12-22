"""Collect architecture markers from explicitly selected local project trees."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from .build import safe

MAX_MARKERS = 1000
MAX_DEPTH = 6

MARKERS = {
    "rook-dashboard": ("dashboard", "Dashboard and Kanban interface"),
    "kanban": ("board", "Kanban board"),
    "working-notes": ("website", "Working Notes website"),
    "metrics-collector": ("cost-analysis", "Resource and cost collection"),
    "n8n": ("workflow-engine", "Workflow automation engine"),
    "gitlab": ("git-service", "Git hosting and CI/CD"),
    "keycloak": ("identity-provider", "Identity and access management"),
    "discord": ("connector", "Discord integration"),
    "telegram": ("connector", "Telegram integration"),
    "openclaw": ("agent-platform", "OpenClaw agent platform"),
    "hermes": ("agent-platform", "Hermes agent platform"),
}


def collect(source_roots):
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    objects = {}
    coverage = []

    def add(key, typ, name, purpose, source_path, status="dokumentiert"):
        oid = "architecture:" + hashlib.sha256(key.encode()).hexdigest()[:24]
        if oid in objects:
            return oid
        objects[oid] = {"id": oid, "typ": typ, "name": safe(name, 180), "version": "",
                        "status": status, "zweck": safe(purpose, 240), "attribute": {},
                        "beziehungen": [], "belege": [{"nachweis": status,
                        "zeitpunkt": stamp, "quelle": safe(source_path, 240)}],
                        "luecken": ["Runtime placement and execution are not proven by a filesystem marker"]}
        return oid

    for alias, root in source_roots:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", alias):
            raise ValueError("Invalid source alias")
        root = root.resolve()
        found = 0
        if not root.is_dir() or root.is_symlink():
            coverage.append({"katalog": alias + "-architecture-markers", "status": "unbekannt"})
            continue
        for current, dirs, files in os.walk(root, topdown=True, followlinks=False):
            current_path = Path(current)
            depth = len(current_path.relative_to(root).parts)
            dirs[:] = [d for d in dirs if d not in {".git", "node_modules", ".venv", "venv", "__pycache__", "logs", "cache", "sessions"}]
            names = set(current_path.parts)
            for marker, (typ, purpose) in MARKERS.items():
                if marker in names or marker in current_path.name.lower():
                    add(alias + ":marker:" + marker, typ, marker, purpose, str(current_path))
                    found += 1
                    if found >= MAX_MARKERS:
                        dirs[:] = []
                        break
            for file_name in files:
                lower = file_name.lower()
                if not (lower.endswith(".service") or lower.endswith(".timer")):
                    continue
                stem = file_name.rsplit(".", 1)[0]
                purpose = "Scheduled system task" if lower.endswith(".timer") else "System service"
                typ = "zeitplan" if lower.endswith(".timer") else "dienst"
                add(alias + ":" + str(current_path / file_name), typ, stem, purpose,
                    str(current_path / file_name), "konfiguriert")
            if depth >= MAX_DEPTH:
                dirs[:] = []
            if found >= MAX_MARKERS:
                break
        coverage.append({"katalog": alias + "-architecture-markers", "status": "teilweise" if found else "unbekannt"})
    return {"schema": "KATASTER-1", "erhoben_am": stamp, "objekte": list(objects.values()),
            "catalog_status": coverage, "befunde": []}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", required=True, metavar="ALIAS=PATH")
    parser.add_argument("--output", "-o", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        pairs = [value.split("=", 1) for value in args.root]
        if any(len(pair) != 2 for pair in pairs):
            raise ValueError("Roots must use ALIAS=PATH")
        data = collect([(alias, Path(path)) for alias, path in pairs])
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        print(f"Collected {len(data['objekte'])} architecture marker objects; review evidence and gaps.")
    except (OSError, ValueError):
        print("Collection failed: check roots and exclusive output path.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
