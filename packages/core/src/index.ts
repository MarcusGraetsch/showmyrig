export type PrivacyMode = "private" | "public";
export type RigState = "ist" | "soll";
export type PrivacyClassification = "public" | "internal" | "confidential" | "secret";
export type Layer = "infra" | "platform" | "network" | "storage" | "iam" | "observability" | "agent" | "workflow" | "data" | "governance";

export interface RigNode {
  id: string; type: string; label: string; layer: Layer; provider?: string;
  attributes?: Record<string, unknown>; privacy_classification: PrivacyClassification;
  position: { x: number; y: number };
}
export interface RigEdge {
  id: string; source: string; target: string; kind: string;
  direction?: "unidirectional" | "bidirectional"; label?: string; protocol?: string;
  privacy_classification: PrivacyClassification;
}
export interface GovernancePolicy { id: string; name: string; status: "compliant" | "non_compliant" | "unknown" | "not_applicable"; severity: "low" | "medium" | "high" | "critical" }
export interface Governance { policies: GovernancePolicy[]; owners: string[]; compliance_tags: string[]; last_reviewed?: string }
export interface Rig { meta: { name: string; schema_version: "1.0.0"; mode: PrivacyMode; state: RigState; timestamp?: string; privacy_seed?: string }; nodes: RigNode[]; edges: RigEdge[]; governance: Governance }
export interface RigDiff { added: string[]; modified: string[]; removed: string[]; unchanged: string[] }
export interface ValidationIssue { path: string; message: string }
export interface PolicyFinding { id: string; rule: string; severity: "low" | "medium" | "high" | "critical"; message: string; node_id?: string; edge_id?: string }
export { redactPublic } from "./redaction.js";
export type { PreShareDiffEntry, RedactionChange, RedactionResult } from "./redaction.js";

export function evaluatePolicies(rig: Rig): PolicyFinding[] {
  const findings: PolicyFinding[] = [];
  const nodes = new Map(rig.nodes.map((node) => [node.id, node]));
  for (const edge of rig.edges) {
    if (edge.protocol?.toLowerCase() === "http") findings.push({ id: `policy-http-${edge.id}`, rule: "no-insecure-http", severity: "high", message: "HTTP edge has no transport security guarantee.", edge_id: edge.id });
  }
  for (const node of rig.nodes) {
    if (["agent", "ai_harness"].includes(node.type) && !node.attributes?.guardrail_profile) findings.push({ id: `policy-guardrail-${node.id}`, rule: "agent-guardrails-required", severity: "critical", message: "Agent or harness has no declared guardrail profile.", node_id: node.id });
    if (node.type === "llm_endpoint" && rig.meta.mode === "public" && !node.attributes?.auth && !node.attributes?.authorization) findings.push({ id: `policy-inference-auth-${node.id}`, rule: "public-inference-auth", severity: "critical", message: "Public inference endpoint has no declared authorization.", node_id: node.id });
    if (rig.meta.mode === "public" && node.privacy_classification === "secret") findings.push({ id: `policy-secret-public-${node.id}`, rule: "no-secret-public", severity: "critical", message: "Secret-classified node remains in public mode.", node_id: node.id });
  }
  for (const finding of findings) if (finding.node_id && !nodes.has(finding.node_id)) finding.message = "Policy finding references an unavailable node.";
  return findings.sort((a, b) => a.id.localeCompare(b.id));
}

export function validateRig(rig: unknown): rig is Rig {
  return validateRigDetailed(rig).length === 0;
}

export function validateRigDetailed(rig: unknown): ValidationIssue[] {
  const issues: ValidationIssue[] = [];
  const issue = (path: string, message: string) => issues.push({ path, message });
  if (!rig || typeof rig !== "object") return [{ path: "", message: "must be an object" }];
  const value = rig as Partial<Rig>;
  if (!value.meta) issue("meta", "is required");
  else {
    if (value.meta.schema_version !== "1.0.0") issue("meta.schema_version", "must be 1.0.0");
    if (value.meta.mode !== "private" && value.meta.mode !== "public") issue("meta.mode", "must be private or public");
    if (value.meta.state !== "ist" && value.meta.state !== "soll") issue("meta.state", "must be ist or soll");
  }
  if (!Array.isArray(value.nodes)) issue("nodes", "must be an array");
  if (!Array.isArray(value.edges)) issue("edges", "must be an array");
  if (!value.governance) issue("governance", "is required");
  else {
    if (!Array.isArray(value.governance.policies)) issue("governance.policies", "must be an array");
    if (!Array.isArray(value.governance.owners)) issue("governance.owners", "must be an array");
    if (!Array.isArray(value.governance.compliance_tags)) issue("governance.compliance_tags", "must be an array");
  }
  if (!Array.isArray(value.nodes) || !Array.isArray(value.edges)) return issues;
  const ids = new Set<string>();
  for (const [index, node] of value.nodes.entries()) {
    const path = `nodes[${index}]`;
    if (!node || typeof node !== "object") { issue(path, "must be an object"); continue; }
    if (typeof node.id !== "string" || !node.id) issue(`${path}.id`, "must be a non-empty string");
    else if (ids.has(node.id)) issue(`${path}.id`, "must be unique");
    else ids.add(node.id);
    if (typeof node.label !== "string" || !node.label) issue(`${path}.label`, "must be a non-empty string");
    if (typeof node.type !== "string" || !node.type) issue(`${path}.type`, "must be a non-empty string");
    if (typeof node.layer !== "string") issue(`${path}.layer`, "must be a string");
    if (!node.position || typeof node.position.x !== "number" || typeof node.position.y !== "number") issue(`${path}.position`, "must contain numeric x and y");
  }
  const edgeIds = new Set<string>();
  for (const [index, edge] of value.edges.entries()) {
    const path = `edges[${index}]`;
    if (!edge || typeof edge !== "object") { issue(path, "must be an object"); continue; }
    if (typeof edge.id !== "string" || !edge.id) issue(`${path}.id`, "must be a non-empty string");
    else if (edgeIds.has(edge.id)) issue(`${path}.id`, "must be unique");
    else edgeIds.add(edge.id);
    if (typeof edge.source !== "string" || !ids.has(edge.source)) issue(`${path}.source`, "must reference an existing node");
    if (typeof edge.target !== "string" || !ids.has(edge.target)) issue(`${path}.target`, "must reference an existing node");
    if (typeof edge.kind !== "string" || !edge.kind) issue(`${path}.kind`, "must be a non-empty string");
  }
  return issues;
}

function canonical(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(canonical).join(",")}]`;
  if (value && typeof value === "object") {
    return `{${Object.entries(value).sort(([a], [b]) => a.localeCompare(b)).map(([key, item]) => `${JSON.stringify(key)}:${canonical(item)}`).join(",")}}`;
  }
  return JSON.stringify(value);
}
export function diffRigs(ist: Rig, soll: Rig): RigDiff {
  const before = new Map(ist.nodes.map(node => [node.id, canonical(node)]));
  const after = new Map(soll.nodes.map(node => [node.id, canonical(node)]));
  const added: string[] = [], modified: string[] = [], removed: string[] = [], unchanged: string[] = [];
  for (const [id, value] of after) !before.has(id) ? added.push(id) : before.get(id) === value ? unchanged.push(id) : modified.push(id);
  for (const id of before.keys()) if (!after.has(id)) removed.push(id);
  return { added: added.sort(), modified: modified.sort(), removed: removed.sort(), unchanged: unchanged.sort() };
}
