import type { Rig, RigEdge, RigNode } from "./index.js";

export interface RedactionChange { path: string; action: "pseudonymized" | "removed" | "masked" }
export interface PreShareDiffEntry extends RedactionChange { before: unknown; after: unknown }
export interface RedactionResult { rig: Rig; changes: RedactionChange[]; diff: PreShareDiffEntry[] }

const SECRET_KEY = /(token|secret|password|passwd|authorization|credential|private.?key|api.?key|tenant.?id)/i;
const SENSITIVE_KEY = /(host|hostname|domain|ip|address|path|url|endpoint)/i;
const SECRET_VALUE = /(-----BEGIN|bearer\s+|sk-[a-z0-9_-]{8,}|gh[pousr]_|AKIA[0-9A-Z]{8,}|xox[baprs]-|eyJ[a-z0-9_-]+\.[a-z0-9_-]+\.[a-z0-9_-]+)/i;
const IPV4 = /\b(?:\d{1,3}\.){3}\d{1,3}\b/g;
const IPV6 = /\b(?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{1,4}\b/gi;
const INTERNAL_HOST = /\b[a-z0-9][a-z0-9.-]*\.(?:internal|local|lan|corp|home|intranet)\b/gi;

function hash(value: string, seed: string): string {
  let state = 2166136261;
  for (const char of `${seed}:${value}`) { state ^= char.codePointAt(0) ?? 0; state = Math.imul(state, 16777619) >>> 0; }
  return state.toString(36).padStart(7, "0");
}
function pseudonym(value: string, seed: string, kind: string): string { return `rig-${kind}-${hash(value, seed)}`; }
function redactString(value: string, seed: string, key: string): { value: string; changed: boolean; action: RedactionChange["action"] } {
  if (SECRET_VALUE.test(value) || SECRET_KEY.test(key)) return { value: "[redacted]", changed: value !== "[redacted]", action: "masked" };
  let output = value.replace(IPV4, match => pseudonym(match, seed, "ip"));
  output = output.replace(IPV6, match => pseudonym(match, seed, "ip"));
  output = output.replace(INTERNAL_HOST, match => pseudonym(match, seed, "host"));
  if (SENSITIVE_KEY.test(key) && output === value && value.length > 0) output = pseudonym(value, seed, "value");
  return { value: output, changed: output !== value, action: "pseudonymized" };
}
function redactValue(value: unknown, seed: string, key: string, path: string, record: (path: string, action: RedactionChange["action"], before: unknown, after: unknown) => void): unknown {
  if (typeof value === "string") {
    const result = redactString(value, seed, key);
    if (result.changed) record(path, result.action, value, result.value);
    return result.value;
  }
  if (Array.isArray(value)) return value.map((item, index) => redactValue(item, seed, key, `${path}[${index}]`, record));
  if (value && typeof value === "object") return Object.fromEntries(Object.entries(value).map(([childKey, child]) => [childKey, redactValue(child, seed, childKey, `${path}.${childKey}`, record)]));
  return value;
}

export function redactPublic(rig: Rig, seed = rig.meta.privacy_seed ?? "showmyrig"): RedactionResult {
  const changes: RedactionChange[] = [];
  const diff: PreShareDiffEntry[] = [];
  const record = (path: string, action: RedactionChange["action"], before: unknown, after: unknown) => { changes.push({ path, action }); diff.push({ path, action, before, after }); };
  const nodeIds = new Map(rig.nodes.map(node => [node.id, pseudonym(node.id, seed, "node")]));
  const nodes: RigNode[] = rig.nodes.map((node, index) => {
    const attributes = node.privacy_classification === "secret" ? {} : redactValue(node.attributes ?? {}, seed, "attributes", `nodes[${index}].attributes`, record) as Record<string, unknown>;
    if (node.privacy_classification === "secret" && Object.keys(node.attributes ?? {}).length) record(`nodes[${index}].attributes`, "removed", node.attributes, {});
    const label = redactString(node.label, seed, "label");
    if (label.changed) record(`nodes[${index}].label`, label.action, node.label, label.value);
    return { ...node, id: nodeIds.get(node.id)!, label: label.value, attributes, privacy_classification: node.privacy_classification === "secret" ? "confidential" : node.privacy_classification };
  });
  const edges: RigEdge[] = rig.edges.map(edge => ({ ...edge, id: pseudonym(edge.id, seed, "edge"), source: nodeIds.get(edge.source) ?? pseudonym(edge.source, seed, "node"), target: nodeIds.get(edge.target) ?? pseudonym(edge.target, seed, "node"), label: edge.label ? redactString(edge.label, seed, "label").value : edge.label, protocol: edge.protocol ? redactString(edge.protocol, seed, "protocol").value : edge.protocol }));
  return { rig: { ...rig, meta: { ...rig.meta, mode: "public", privacy_seed: undefined }, nodes, edges }, changes, diff };
}
