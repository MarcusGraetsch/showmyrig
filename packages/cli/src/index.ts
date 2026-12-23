import type { Rig, RigEdge, RigNode } from "@showmyrig/core";

export interface Scanner { readonly name: string; scan(input: unknown): Promise<Partial<Rig>>; }
type RecordValue = Record<string, unknown>;
const asRecord = (value: unknown): RecordValue => value && typeof value === "object" && !Array.isArray(value) ? value as RecordValue : {};
const text = (value: unknown, fallback = "") => typeof value === "string" && value ? value : fallback;
const node = (id: string, type: string, label: string, layer: RigNode["layer"], provider: string, attributes: RecordValue = {}): RigNode => ({ id, type, label, layer, provider, attributes, privacy_classification: "internal", position: { x: 0, y: 0 } });
const edge = (id: string, source: string, target: string, kind: string): RigEdge => ({ id, source, target, kind, privacy_classification: "internal" });
function base(name: string, nodes: RigNode[], edges: RigEdge[]): Partial<Rig> { return { meta: { name, schema_version: "1.0.0", mode: "private", state: "ist" }, nodes, edges, governance: { policies: [], owners: [], compliance_tags: [] } }; }

export function scanCompose(document: unknown, source = "compose"): Partial<Rig> {
  const root = asRecord(document), services = asRecord(root.services), nodes: RigNode[] = [], edges: RigEdge[] = [];
  const serviceNames = new Set(Object.keys(services));
  for (const [name, raw] of Object.entries(services).sort(([a], [b]) => a.localeCompare(b))) {
    const service = asRecord(raw), id = `${source}:service:${name}`;
    const attributes: RecordValue = {};
    if (typeof service.image === "string") attributes.image = service.image;
    if (typeof service.replicas === "number") attributes.replicas = service.replicas;
    nodes.push(node(id, "container", name, "infra", "docker-compose", attributes));
    const depends = Array.isArray(service.depends_on) ? service.depends_on : Object.keys(asRecord(service.depends_on));
    for (const target of depends.filter((value): value is string => typeof value === "string").filter((target) => serviceNames.has(target)).sort()) edges.push(edge(`${id}:depends-on:${target}`, id, `${source}:service:${target}`, "depends_on"));
  }
  return base(`Docker Compose · ${source}`, nodes, edges);
}

export function scanKubernetes(documents: unknown[], source = "kubernetes"): Partial<Rig> {
  const nodes: RigNode[] = [], edges: RigEdge[] = [], ids = new Map<string, string>();
  for (const raw of documents) {
    const document = asRecord(raw), metadata = asRecord(document.metadata), name = text(metadata.name, "unnamed"), kind = text(document.kind, "Resource"), namespace = text(metadata.namespace, "cluster");
    if (kind === "List") continue;
    const id = `${source}:${kind.toLowerCase()}:${namespace}:${name}`;
    const layer: RigNode["layer"] = ["Service", "Ingress", "NetworkPolicy"].includes(kind) ? "network" : ["PersistentVolume", "PersistentVolumeClaim", "ConfigMap", "Secret"].includes(kind) ? "storage" : "platform";
    const spec = asRecord(document.spec), attributes: RecordValue = {};
    if (typeof spec.replicas === "number") attributes.replicas = spec.replicas;
    if (typeof spec.type === "string") attributes.service_type = spec.type;
    nodes.push(node(id, kind.toLowerCase(), name, layer, "kubernetes", attributes)); ids.set(`${kind}:${namespace}:${name}`, id);
    const owners = Array.isArray(metadata.ownerReferences) ? metadata.ownerReferences : [];
    for (const owner of owners.map(asRecord)) { const ownerId = ids.get(`${text(owner.kind)}:${namespace}:${text(owner.name)}`); if (ownerId) edges.push(edge(`${ownerId}:owns:${id}`, ownerId, id, "owned_by")); }
  }
  return base(`Kubernetes · ${source}`, nodes, edges);
}

function configuredEntries(value: unknown): Array<[string, RecordValue]> {
  if (Array.isArray(value)) return value.map((entry, index) => [text(asRecord(entry).name, text(asRecord(entry).id, `item-${index + 1}`)), asRecord(entry)] as [string, RecordValue]);
  return Object.entries(asRecord(value)).map(([name, entry]) => [name, asRecord(entry)]);
}
function scanHarness(document: unknown, source: string, harness: "openclaw" | "hermes"): Partial<Rig> {
  const root = asRecord(document), nodes: RigNode[] = [], edges: RigEdge[] = [], prefix = `${source}:${harness}`;
  const runtimeId = `${prefix}:runtime`;
  nodes.push(node(runtimeId, "ai_harness", harness === "openclaw" ? "OpenClaw" : "Hermes", "agent", harness, {}));
  const groups = harness === "openclaw" ? [["agents", "agent"], ["skills", "skill"], ["models", "llm_endpoint"], ["mcp", "mcp_server"]] : [["profiles", "agent"], ["agents", "agent"], ["tools", "tool"], ["models", "llm_endpoint"], ["memory", "memory"]];
  for (const [key, type] of groups) {
    for (const [name, entry] of configuredEntries(root[key])) {
      const id = `${prefix}:${key}:${name}`;
      const provider = text(entry.provider, text(entry.type, harness));
      const attributes: RecordValue = {};
      if (typeof entry.version === "string") attributes.version = entry.version;
      nodes.push(node(id, type, name, type === "memory" || type === "llm_endpoint" ? "data" : "agent", provider, attributes));
      edges.push(edge(`${runtimeId}:uses:${id}`, runtimeId, id, type === "tool" || type === "mcp_server" ? "tool_call" : "configured_for"));
    }
  }
  return base(`${harness} configuration · ${source}`, nodes, edges);
}
export function scanOpenClaw(document: unknown, source = "openclaw"): Partial<Rig> { return scanHarness(document, source, "openclaw"); }
export function scanHermes(document: unknown, source = "hermes"): Partial<Rig> { return scanHarness(document, source, "hermes"); }

export const scanners: Scanner[] = [];
