"""Read explicitly selected OpenClaw/Hermes homes into metadata-only snapshots."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import re
import stat
import sys
from pathlib import Path

from .build import safe

MAX_BYTES = 4 * 1024 * 1024
MAX_ITEMS = 2000
IDENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@+:-]{0,95}\Z")
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@+:/-]{0,119}\Z")
CRON = re.compile(r"[0-9*?,/LW#H-]+(?: +[0-9*?,/LW#H-]+){4,5}\Z", re.I)
URL = re.compile(r"https?://[^\s<>\"']{4,240}\Z", re.I)


def identifier(value, model=False):
    """Technical IDs only; no free-text labels, commands, URLs or templates."""
    pattern = MODEL if model else IDENT
    if not isinstance(value, str) or not pattern.fullmatch(value):
        return None
    if "://" in value or ".." in value or safe(value, 120) != value:
        return None
    return value


def mapping(value):
    return value if isinstance(value, dict) else {}


def entries(value):
    return list(mapping(value).items())[:MAX_ITEMS]


def sequence(value):
    return value[:MAX_ITEMS] if isinstance(value, list) else []


def enabled(value, fallback="configured"):
    if type(value) is bool:
        return "enabled (config)" if value else "disabled (config)"
    return fallback


def skill_metadata(scope, rel, hermes=False):
    """Extract frontmatter only; never export the skill instruction body."""
    text = scope.prefix(rel)
    has_frontmatter = text.startswith("---") and text.count("---") >= 2
    if not has_frontmatter and not text.lstrip().startswith("#"):
        return {}, ""
    block = text.split("---", 2)[1] if has_frontmatter else ""
    values = {}
    for line in block.splitlines()[:80]:
        match = re.match(r"^\s*(name|description|author|homepage|repository|source|url)\s*:\s*(.*?)\s*$", line, re.I)
        if not match:
            continue
        key, value = match.group(1).lower(), match.group(2).strip().strip("'\"")
        if value in ("", ">", "|", "null", "None"):
            continue
        value = safe(value, 240)
        if value != "[redacted]":
            values[key] = value
    if not values.get("description"):
        body = text.split("---", 2)[2] if has_frontmatter else text
        paragraph = []
        for line in body.splitlines()[:80]:
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("```"):
                if paragraph:
                    break
                continue
            if line.startswith(("- ", "* ", "> ")):
                continue
            paragraph.append(line)
            if len(" ".join(paragraph)) >= 120:
                break
        summary = safe(" ".join(paragraph), 240)
        summary = re.sub(r"https?://\S+", "[link omitted]", summary)
        summary = re.sub(r"\s+", " ", summary).strip()
        if ". " in summary:
            summary = summary.split(". ", 1)[0] + "."
        if summary and summary != "[redacted]":
            values["description"] = summary
    url = next((values.get(k) for k in ("homepage", "repository", "source", "url") if values.get(k)), "")
    if not URL.fullmatch(url or ""):
        url = ""
    if not url and hermes and values.get("author", "").lower() in ("hermes agent", "nous research"):
        name = values.get("name", "")
        if identifier(name):
            url = "https://github.com/NousResearch/hermes-agent/tree/main/skills/" + name
    return values, url


class Scope:
    """Fixed-path, bounded reads; never follow child symlinks."""
    def __init__(self, path):
        if not path.is_dir() or path.is_symlink():
            raise ValueError("Selected home must be an existing non-symlink directory")
        self.base = path.resolve()

    def path(self, rel):
        path = self.base
        for part in Path(rel).parts:
            if part in ("..", ".", "/"):
                return None
            path /= part
            if path.is_symlink():
                return None
        return path

    def children(self, rel):
        path = self.path(rel)
        if path is None or not path.is_dir():
            return []
        try:
            # Bound enumeration as well as result size.
            from itertools import islice
            return sorted((p.name for p in islice(path.iterdir(), MAX_ITEMS)
                           if not p.is_symlink() and p.is_dir()))
        except OSError:
            return []

    def regular(self, rel):
        path = self.path(rel)
        return path is not None and path.is_file()

    def prefix(self, rel, limit=65536):
        """Read a bounded prefix for Markdown frontmatter metadata."""
        path = self.path(rel)
        if path is None or not path.is_file():
            return ""
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as f:
                raw = f.read(limit)
            return raw.decode("utf-8", errors="replace")
        except OSError:
            return ""

    def load(self, rel):
        path = self.path(rel)
        if path is None or not path.is_file():
            return None
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as f:
                info = os.fstat(f.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
                    return None
                raw = f.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                return None
            if path.suffix in (".yaml", ".yml"):
                import yaml
                data = yaml.safe_load(raw)
            else:
                try:
                    data = json.loads(raw.decode("utf-8-sig"))
                except (ValueError, UnicodeError):
                    import json5
                    data = json5.loads(raw.decode("utf-8-sig"))
            return data if isinstance(data, (dict, list)) else None
        except Exception:
            # Parser exceptions can contain secret-bearing source text.
            return None


class Inventory:
    def __init__(self):
        self.stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.objects = {}
        self.coverage = []

    def add(self, scope, kind, key, name, proof="konfiguriert", status="configured", attrs=None, purpose=""):
        oid = scope + ":" + kind + ":" + hashlib.sha256(key.encode()).hexdigest()[:20]
        if oid not in self.objects:
            self.objects[oid] = {
                "id": oid, "typ": kind, "name": name, "status": status, "version": "",
                "zweck": purpose, "attribute": attrs or {}, "beziehungen": [], "luecken": [],
                "belege": [],
            }
        item = self.objects[oid]
        ev = {"nachweis": proof, "zeitpunkt": self.stamp, "quelle": "selected agent metadata"}
        if ev not in item["belege"]:
            item["belege"].append(ev)
        # Explicit config enablement takes precedence over directory presence.
        if proof == "konfiguriert" and status != "configured":
            item["status"] = status
        return oid

    def edge(self, src, dst, kind, proof="konfiguriert", target_source=None):
        edge = {"art": kind, "ziel": dst, "nachweis": proof}
        if target_source:
            edge["ziel_snapshot"] = target_source
        if edge not in self.objects[src]["beziehungen"]:
            self.objects[src]["beziehungen"].append(edge)

    def cover(self, code, available):
        self.coverage.append({"katalog": code, "status": "teilweise" if available else "unbekannt"})

    def output(self):
        return {"schema": "KATASTER-1", "erhoben_am": self.stamp,
                "objekte": list(self.objects.values()), "catalog_status": self.coverage,
                "befunde": []}


def discover(inv, scope, prefix, platform, config, hermes=False, legacy_jobs=None,
             host_source=None, workspaces=()):
    p = inv.add(prefix, "plattform", "platform", platform,
                "beobachtet", "home observed")
    if host_source:
        # Operator asserts location, not running state. Linux collector emits ID host.
        inv.edge(p, "host", "located_on", "dokumentiert", host_source)

    def capability(kind, name, proof="konfiguriert", status="configured", attrs=None, purpose=""):
        n = identifier(name, model=(kind == "modell"))
        if n is None:
            return None
        oid = inv.add(prefix, kind, n, n, proof, status, attrs=attrs, purpose=purpose)
        inv.edge(oid, p, "configured_in" if proof == "konfiguriert" else "enthalten_in", proof)
        return oid

    def model_for(owner, model):
        model = mapping(model).get("default" if hermes else "primary") if isinstance(model, dict) else model
        if isinstance(model, str):
            oid = capability("modell", model)
            if oid:
                inv.edge(owner, oid, "configured_model")

    # Directory metadata only: no skill instructions or plugin source code.
    for name in scope.children("skills"):
        if scope.regular(Path("skills") / name / "SKILL.md"):
            meta, url = skill_metadata(scope, Path("skills") / name / "SKILL.md", hermes)
            attrs = {"source_url": url} if url else {}
            purpose = meta.get("description", "Local skill; no short description recorded.")
            capability("skill", name, "beobachtet", "skill files present", attrs, purpose)
        elif hermes:
            for child in scope.children(Path("skills") / name):
                if scope.regular(Path("skills") / name / child / "SKILL.md"):
                    rel = Path("skills") / name / child / "SKILL.md"
                    meta, url = skill_metadata(scope, rel, hermes)
                    attrs = {"source_url": url} if url else {}
                    purpose = meta.get("description", "Local skill; no short description recorded.")
                    capability("skill", child, "beobachtet", "skill files present", attrs, purpose)
    # OpenClaw's conventional workspace is inside its home, but external
    # workspaces are scanned only when the operator explicitly names them.
    workspace_scopes = list(workspaces)
    default_ws = scope.path("workspace")
    if not hermes and default_ws is not None and default_ws.is_dir():
        workspace_scopes.append(Scope(default_ws))
    for ws in workspace_scopes:
        for name in ws.children("skills"):
            if ws.regular(Path("skills") / name / "SKILL.md"):
                meta, url = skill_metadata(ws, Path("skills") / name / "SKILL.md", False)
                attrs = {"source_url": url} if url else {}
                purpose = meta.get("description", "Local skill; no short description recorded.")
                capability("skill", name, "beobachtet", "skill files present", attrs, purpose)
    for folder in ("plugins", "extensions"):
        for name in scope.children(folder):
            if any(scope.regular(Path(folder) / name / manifest)
                   for manifest in ("openclaw.plugin.json", "plugin.yaml", "plugin.json")):
                capability("plugin", name, "beobachtet", "plugin files present")
    inv.cover(prefix + "-files", True)

    cfg = mapping(config)
    inv.cover(prefix + "-config", isinstance(config, dict))
    agents = {}
    if hermes:
        # A selected Hermes home is a profile boundary; no claim of runtime activity.
        agent = inv.add(prefix, "agent", "profile", "Hermes profile", "beobachtet", "profile home observed")
        inv.edge(agent, p, "enthalten_in", "beobachtet")
        model_for(agent, cfg.get("model"))
        for name, _ in entries(cfg.get("mcp_servers")):
            capability("mcp-server", name)
        for name, _ in entries(cfg.get("plugins")):
            # Only literal enabled state is imported. Unknown plugin schema is not interpreted.
            val = mapping(cfg["plugins"][name]).get("enabled")
            if type(val) is bool:
                capability("plugin", name, status=enabled(val))
        agents["profile"] = agent
    else:
        acfg = mapping(cfg.get("agents"))
        defaults = mapping(acfg.get("defaults"))
        model_for(p, defaults.get("model"))
        for name, val in entries(mapping(cfg.get("skills")).get("entries")):
            capability("skill", name, status=enabled(mapping(val).get("enabled")))
        for name, val in entries(mapping(cfg.get("plugins")).get("entries")):
            capability("plugin", name, status=enabled(mapping(val).get("enabled")))
        for name, _ in entries(mapping(cfg.get("mcp")).get("servers")):
            capability("mcp-server", name)
        records = acfg.get("list")
        if not isinstance(records, list):
            records = acfg.get("entries")
        if isinstance(records, dict):
            records = [{"id": k, **{x: v for x, v in mapping(rec).items() if x != "id"}}
                       for k, rec in entries(records)]
        for rec in sequence(records):
            rec = mapping(rec)
            aid = identifier(rec.get("id"))
            if not aid or aid in agents:
                continue
            ag = inv.add(prefix, "agent", aid, aid)
            inv.edge(ag, p, "enthalten_in")
            agents[aid] = ag
            model_for(ag, rec.get("model", defaults.get("model")))
            # This is an allow-list, not actual execution/use (empty means no grants).
            for skill in sequence(rec.get("skills", defaults.get("skills"))):
                sid = capability("skill", skill)
                if sid:
                    inv.edge(ag, sid, "allows_skill")

    # Explicit JSON exports/legacy formats only. Never open state SQLite or invoke agent CLIs.
    jobs = scope.load("cron/jobs.json") if hermes else legacy_jobs
    if isinstance(jobs, dict):
        jobs = jobs.get("jobs")
    inv.cover(prefix + "-jobs", isinstance(jobs, list))
    for index, value in enumerate(sequence(jobs), start=1):
        if not isinstance(value, dict):
            continue
        job = value
        # Job titles, IDs, prompts, payloads, commands, destinations and arbitrary
        # schedule text may contain secrets. Use opaque ordinal labels only.
        key = str(index)
        raw_label = job.get("name", job.get("label", job.get("title")))
        safe_label = safe(raw_label, 80) if isinstance(raw_label, str) else ""
        label = safe_label if safe_label != "[redacted]" and not re.search(r"(?i)(private|secret|token|password|credential|prompt|content)", safe_label) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _./:@+\-]{0,79}", safe_label.strip()) else "Scheduled workflow " + key
        owner_label = identifier(job.get("agentId"))
        purpose = "Scheduled automation" + (" for " + owner_label if owner_label else "")
        workflow = inv.add(prefix, "workflow", "job-" + key, label.strip(),
                           status=enabled(job.get("enabled")), purpose=purpose)
        inv.edge(workflow, p, "enthalten_in")
        owner = agents.get("profile") if hermes else agents.get(identifier(job.get("agentId")))
        if owner:
            inv.edge(workflow, owner, "configured_in" if hermes else "configured_for")
        for skill in sequence(job.get("skills")) if hermes else []:
            sid = capability("skill", skill)
            if sid:
                inv.edge(workflow, sid, "configured_skill")
        schedule = mapping(job.get("schedule"))
        expr = schedule.get("expr", schedule.get("cron", schedule.get("expression")))
        attrs = {}
        if isinstance(expr, str) and len(expr) <= 80 and CRON.fullmatch(expr) and safe(expr, 80) == expr:
            attrs["cron"] = expr
        every = schedule.get("everyMs")
        minutes = schedule.get("minutes")
        if type(every) is int and 0 < every <= 10**12:
            attrs["frequenz"] = str(every) + " ms"
        elif type(minutes) is int and 0 < minutes <= 10**8:
            attrs["frequenz"] = str(minutes) + " min"
        # Avoid exporting exact one-time timestamps or free-text schedules.
        kind = schedule.get("kind")
        if attrs or kind in ("cron", "every", "at", "interval", "once"):
            trigger = inv.add(prefix, "zeitplan", "job-" + key, "Schedule " + key, attrs=attrs)
            inv.edge(trigger, workflow, "triggers")


def discover_coding_agent(inv, scope, prefix, platform, host_source=None):
    """Collect bounded metadata markers for Codex or Claude Code homes."""
    p = inv.add(prefix, "plattform", "platform", platform,
                "beobachtet", "home observed")
    if host_source:
        inv.edge(p, "host", "located_on", "dokumentiert", host_source)

    for folder, kind, marker in (
        ("skills", "skill", "SKILL.md"),
        ("plugins", "plugin", None),
        ("extensions", "plugin", None),
        ("hooks", "werkzeug", None),
        ("commands", "werkzeug", None),
    ):
        for name in scope.children(folder):
            if marker and not scope.regular(Path(folder) / name / marker):
                continue
            oid = inv.add(prefix, kind, name, name, "beobachtet", "file marker present")
            inv.edge(oid, p, "enthalten_in", "beobachtet")
    inv.cover(prefix + "-files", True)

    config = None
    for rel in ("settings.json", "settings.local.json", "config.json"):
        loaded = scope.load(rel)
        if isinstance(loaded, dict):
            config = loaded
            inv.cover(prefix + "-config", True)
            break
    if config is None:
        inv.cover(prefix + "-config", False)
        return

    model = config.get("model")
    if isinstance(model, str) and identifier(model, model=True):
        mid = inv.add(prefix, "modell", model, model, "konfiguriert", "configured")
        inv.edge(p, mid, "configured_model")

    mcp = config.get("mcpServers", config.get("mcp_servers"))
    if isinstance(mcp, dict):
        for name in list(mcp)[:MAX_ITEMS]:
            if identifier(name):
                mid = inv.add(prefix, "mcp-server", name, name)
                inv.edge(mid, p, "configured_in")
    inv.cover(prefix + "-mcp", isinstance(mcp, dict))


def collect(openclaw_root=None, hermes_roots=(), jobs_json=None, host_source=None,
            openclaw_workspaces=(), codex_root=None, claude_root=None):
    if not openclaw_root and not hermes_roots and not codex_root and not claude_root:
        raise ValueError("Select at least one agent home")
    if host_source and not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", host_source):
        raise ValueError("Invalid host source alias")
    if (jobs_json or openclaw_workspaces) and not openclaw_root:
        raise ValueError("OpenClaw jobs require an OpenClaw home")
    inv = Inventory()
    if openclaw_root:
        scope = Scope(openclaw_root)
        inv.cover("oc-json5-parser", importlib.util.find_spec("json5") is not None)
        jobs = None
        if jobs_json:
            # Explicitly selected, dedicated JSON export only; no arbitrary suffix.
            if jobs_json.suffix != ".json":
                raise ValueError("Select a JSON jobs export")
            jobs = Scope(jobs_json.parent).load(jobs_json.name)
        discover(inv, scope, "oc", "OpenClaw", scope.load("openclaw.json"),
                 legacy_jobs=jobs, host_source=host_source,
                 workspaces=[Scope(ws) for ws in openclaw_workspaces])
    if hermes_roots:
        inv.cover("hm-yaml-parser", importlib.util.find_spec("yaml") is not None)
    for i, root in enumerate(hermes_roots, start=1):
        scope = Scope(root)
        discover(inv, scope, f"hm-{i}", f"Hermes · profile {i}",
                 scope.load("config.yaml"), hermes=True, host_source=host_source)
    for prefix, root, platform in (("cx", codex_root, "Codex"), ("cl", claude_root, "Claude Code")):
        if root:
            discover_coding_agent(inv, Scope(root), prefix, platform, host_source)
    return inv.output()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openclaw-root", type=Path, help="Explicit OpenClaw home")
    parser.add_argument("--openclaw-jobs-json", type=Path, help="Explicit local JSON automation export/legacy jobs file")
    parser.add_argument("--openclaw-workspace", type=Path, action="append", default=[], help="Explicit additional workspace for skill directory metadata")
    parser.add_argument("--hermes-root", type=Path, action="append", default=[], help="Explicit Hermes profile home; repeat for multiple profiles")
    parser.add_argument("--codex-root", type=Path, help="Explicit Codex home")
    parser.add_argument("--claude-root", type=Path, help="Explicit Claude Code home")
    parser.add_argument("--host-source", help="Optional source alias of Linux inventory on this same machine")
    parser.add_argument("--output", "-o", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = collect(args.openclaw_root, args.hermes_root, args.openclaw_jobs_json,
                         args.host_source, args.openclaw_workspace, args.codex_root,
                         args.claude_root)
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=2)
        print(f"Collected {len(result['objekte'])} metadata objects; review coverage and content before sharing.")
    except (OSError, ValueError):
        print("Collection failed: check selected homes, aliases and output (must not already exist).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
