"""Collect metadata for explicitly selected local Git repositories."""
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
from urllib.parse import urlsplit

from .build import safe

MAX_REPOS = 500
MAX_DEPTH = 6
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@+:/-]{0,180}\Z")


def repo_ref(value):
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


def git(args, cwd):
    env = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True,
                                text=True, timeout=15, check=False, env=env)
        return result.stdout if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def roots(path):
    found = []
    path = path.resolve()
    if (path / ".git").is_dir() or (path / ".git").is_file():
        return [path]
    if not path.is_dir() or path.is_symlink():
        return []
    for current, dirs, _files in os.walk(path, topdown=True, followlinks=False):
        current_path = Path(current)
        depth = len(current_path.relative_to(path).parts)
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules", ".venv", "venv", "__pycache__", "cache", "logs"}]
        if (current_path / ".git").is_dir() or (current_path / ".git").is_file():
            found.append(current_path)
        elif depth >= MAX_DEPTH:
            dirs[:] = []
        if len(found) >= MAX_REPOS:
            break
    return found


def collect(source_roots):
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    objects = {}
    catalog = []

    def add(oid, typ, name, attrs=None, relations=()):
        objects[oid] = {"id": oid, "typ": typ, "name": safe(name, 180), "version": "",
                        "status": "beobachtet", "attribute": attrs or {},
                        "beziehungen": [{"art": a, "ziel": b, "nachweis": p} for a, b, p in relations],
                        "belege": [{"nachweis": "beobachtet", "zeitpunkt": stamp,
                                    "quelle": "local Git metadata"}], "luecken": []}

    seen = set()
    for alias, root in source_roots:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", alias):
            raise ValueError("Invalid source alias")
        discovered = roots(root)
        catalog.append({"katalog": alias + "-repositories", "status": "teilweise" if discovered else "unbekannt"})
        for repo in discovered:
            top = git(["rev-parse", "--show-toplevel"], repo)
            if not top:
                continue
            repo = Path(top.strip()).resolve()
            if repo in seen:
                continue
            seen.add(repo)
            key = str(repo)
            rid = "repository:" + hashlib.sha256(key.encode()).hexdigest()[:24]
            branch = (git(["symbolic-ref", "--short", "HEAD"], repo) or "").strip()
            attrs = {"branch": branch} if branch and NAME.fullmatch(branch) else {}
            remote_lines = git(["config", "--get-regexp", r"^remote\..*\.url$"], repo) or ""
            remote_refs = []
            for line in remote_lines.splitlines():
                _key, _, value = line.partition(" ")
                ref = repo_ref(value)
                if ref and ref not in remote_refs:
                    remote_refs.append(ref)
            if remote_refs:
                attrs["host"] = remote_refs[0].split("/", 1)[0]
            add(rid, "repository", repo.name or alias, attrs)
            for index, ref in enumerate(remote_refs, 1):
                ext = "git-remote:" + hashlib.sha256(ref.encode()).hexdigest()[:24]
                if ext not in objects:
                    add(ext, "externer-dienst", ref, {"host": ref.split("/", 1)[0]})
                objects[rid]["beziehungen"].append({"art": "verbindet_mit", "ziel": ext, "nachweis": "beobachtet"})
            markers = {
                ".github/workflows": "pipeline",
                ".gitlab-ci.yml": "pipeline",
                "Dockerfile": "artefakt",
                "Chart.yaml": "artefakt",
                "kustomization.yaml": "artefakt",
                "argocd": "artefakt",
            }
            for marker, typ in markers.items():
                candidate = repo / marker
                if not candidate.exists() or candidate.is_symlink():
                    continue
                if marker == ".github/workflows" and candidate.is_dir():
                    for workflow in sorted(candidate.iterdir())[:100]:
                        if workflow.is_file() and not workflow.is_symlink():
                            mid = "marker:" + hashlib.sha256((key + ":" + str(workflow.relative_to(repo))).encode()).hexdigest()[:24]
                            add(mid, typ, str(workflow.relative_to(repo)),
                                relations=(("enthalten_in", rid, "beobachtet"),))
                    continue
                mid = "marker:" + hashlib.sha256((key + ":" + marker).encode()).hexdigest()[:24]
                add(mid, typ, marker, relations=(("enthalten_in", rid, "beobachtet"),))
    return {"schema": "KATASTER-1", "erhoben_am": stamp, "objekte": list(objects.values()),
            "catalog_status": catalog, "befunde": []}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", required=True, metavar="ALIAS=PATH",
                        help="Explicit local root; repeat for multiple roots")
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
        print(f"Collected {len(data['objekte'])} repository metadata objects; review before sharing.")
    except (OSError, ValueError):
        print("Collection failed: check roots and exclusive output path.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
