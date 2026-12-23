export type PrivacyMode = "private" | "public";
export type RigState = "ist" | "soll";
export type PrivacyClassification = "public" | "internal" | "confidential" | "secret";
export type Layer = "infra" | "platform" | "network" | "storage" | "iam" | "observability" | "agent" | "workflow" | "data" | "governance";

export interface RigNode {
  id: string; type: string; label: string; layer: Layer; provider?: string;
  group_id?: string;
  attributes?: Record<string, unknown>; privacy_classification: PrivacyClassification;
  position: { x: number; y: number };
}
export interface RigEdge {
  id: string; source: string; target: string; kind: string;
  direction?: "unidirectional" | "bidirectional"; label?: string; protocol?: string;
  flow?: "network" | "data" | "control" | "tool_call" | "gitops_sync" | "deployment" | "dependency" | "unknown";
  sequence?: number;
  attributes?: Record<string, unknown>;
  privacy_classification: PrivacyClassification;
}
export interface RigGroup { id: string; label: string; layer: Layer; privacy_classification: PrivacyClassification; parent_id?: string; position?: { x: number; y: number }; width?: number; height?: number }
export interface GovernancePolicy { id: string; name: string; status: "compliant" | "non_compliant" | "unknown" | "not_applicable"; severity: "low" | "medium" | "high" | "critical" }
export interface Governance { policies: GovernancePolicy[]; owners: string[]; compliance_tags: string[]; last_reviewed?: string }
export interface Rig { meta: { name: string; schema_version: "1.0.0"; mode: PrivacyMode; state: RigState; timestamp?: string; privacy_seed?: string }; nodes: RigNode[]; edges: RigEdge[]; groups?: RigGroup[]; governance: Governance }
export interface RigDiff { added: string[]; modified: string[]; removed: string[]; unchanged: string[] }
export interface ValidationIssue { path: string; message: string }
export interface PolicyFinding { id: string; rule: string; severity: "low" | "medium" | "high" | "critical"; message: string; node_id?: string; edge_id?: string; policy_version?: string }
export type RagPattern = "naive-rag" | "hybrid-rag" | "crag" | "graphrag" | "agentic-rag";
export interface RagPatternMatch { pattern: RagPattern; confidence: "low" | "medium" | "high"; node_ids: string[]; rationale: string }
export const POLICY_VERSION = "1.0.0";
export { redactPublic } from "./redaction.js";
export type { PreShareDiffEntry, RedactionChange, RedactionResult } from "./redaction.js";

export function evaluatePolicies(rig: Rig): PolicyFinding[] {
  const findings: PolicyFinding[] = [];
  const add = (finding: Omit<PolicyFinding, "policy_version">) => findings.push({ ...finding, policy_version: POLICY_VERSION });
  const nodes = new Map(rig.nodes.map((node) => [node.id, node]));
  for (const edge of rig.edges) {
    if (edge.protocol?.toLowerCase() === "http") add({ id: `policy-http-${edge.id}`, rule: "no-insecure-http", severity: "high", message: "HTTP edge has no transport security guarantee.", edge_id: edge.id });
  }
  for (const node of rig.nodes) {
    if (["agent", "ai_harness"].includes(node.type) && !node.attributes?.guardrail_profile) add({ id: `policy-guardrail-${node.id}`, rule: "agent-guardrails-required", severity: "critical", message: "Agent or harness has no declared guardrail profile.", node_id: node.id });
    if (node.type === "llm_endpoint" && rig.meta.mode === "public" && !node.attributes?.auth && !node.attributes?.authorization) add({ id: `policy-inference-auth-${node.id}`, rule: "public-inference-auth", severity: "critical", message: "Public inference endpoint has no declared authorization.", node_id: node.id });
    if (rig.meta.mode === "public" && node.privacy_classification === "secret") add({ id: `policy-secret-public-${node.id}`, rule: "no-secret-public", severity: "critical", message: "Secret-classified node remains in public mode.", node_id: node.id });
  }
  if (rig.governance.owners.length === 0) add({ id: "policy-governance-owner", rule: "governance-owner-required", severity: "medium", message: "Rig has no declared governance owner." });
  if (!rig.governance.last_reviewed) add({ id: "policy-governance-review", rule: "governance-review-required", severity: "medium", message: "Rig has no recorded governance review date." });
  for (const finding of findings) if (finding.node_id && !nodes.has(finding.node_id)) finding.message = "Policy finding references an unavailable node.";
  return findings.sort((a, b) => a.id.localeCompare(b.id));
}

export function serializeGovernance(governance: Governance, findings: PolicyFinding[] = [], format: "json" | "yaml" = "json"): string {
  const payload = { policy_version: POLICY_VERSION, governance, findings: [...findings].sort((a, b) => a.id.localeCompare(b.id)) };
  if (format === "json") return `${JSON.stringify(payload, null, 2)}\n`;
  const lines = [`policy_version: ${POLICY_VERSION}`, "governance:", `  owners: [${governance.owners.map((owner) => JSON.stringify(owner)).join(", ")}]`, `  compliance_tags: [${governance.compliance_tags.map((tag) => JSON.stringify(tag)).join(", ")}]`, "  policies:"];
  for (const policy of [...governance.policies].sort((a, b) => a.id.localeCompare(b.id))) lines.push(`    - id: ${JSON.stringify(policy.id)}`, `      name: ${JSON.stringify(policy.name)}`, `      status: ${policy.status}`, `      severity: ${policy.severity}`);
  if (governance.last_reviewed) lines.push(`  last_reviewed: ${JSON.stringify(governance.last_reviewed)}`);
  lines.push("findings:");
  for (const finding of payload.findings) lines.push(`  - id: ${JSON.stringify(finding.id)}`, `    rule: ${JSON.stringify(finding.rule)}`, `    severity: ${finding.severity}`, `    message: ${JSON.stringify(finding.message)}`);
  return `${lines.join("\n")}\n`;
}

export function detectRagPatterns(rig: Rig): RagPatternMatch[] {
  const nodes = rig.nodes, types = new Set(nodes.map((node) => node.type.toLowerCase())), ids = (wanted: string[]) => nodes.filter((node) => wanted.some((term) => node.type.toLowerCase().includes(term))).map((node) => node.id).sort();
  const matches: RagPatternMatch[] = [];
  if (["router", "query_decomposer", "evaluator", "reflection", "tool"].some((type) => types.has(type)) && rig.edges.some((edge) => edge.source === edge.target || edge.kind.includes("loop") || edge.kind.includes("reflect"))) matches.push({ pattern: "agentic-rag", confidence: "medium", node_ids: ids(["router", "query", "agent", "tool", "evaluator"]), rationale: "Router/tool/evaluator loop detected." });
  if (types.has("confidence_evaluator") || types.has("corrective_retrieval") || types.has("crag")) matches.push({ pattern: "crag", confidence: "high", node_ids: ids(["confidence", "evaluator", "retrieval", "llm"]), rationale: "Corrective retrieval evaluator detected." });
  if (types.has("knowledge_graph") || types.has("graph_db") || types.has("entity_extractor")) matches.push({ pattern: "graphrag", confidence: "high", node_ids: ids(["graph", "entity", "vector", "llm"]), rationale: "Graph retrieval component detected." });
  if (types.has("vector_db") && (types.has("search_index") || types.has("bm25")) && (types.has("reranker") || types.has("cross_encoder"))) matches.push({ pattern: "hybrid-rag", confidence: "high", node_ids: ids(["vector", "search", "bm25", "rerank", "llm"]), rationale: "Vector and lexical retrieval with reranking detected." });
  if (types.has("vector_db") && types.has("llm_endpoint")) matches.push({ pattern: "naive-rag", confidence: "medium", node_ids: ids(["query", "vector", "embedding", "llm"]), rationale: "Vector retrieval followed by an LLM endpoint detected." });
  return matches.sort((a, b) => a.pattern.localeCompare(b.pattern));
}

export function exportMermaid(rig: Rig): string {
  const safe = (value: string) => value.replace(/[^a-zA-Z0-9_]/g, "_");
  const nodes = [...rig.nodes].sort((a, b) => a.id.localeCompare(b.id));
  const lines = ["flowchart TD", ...nodes.map((node) => `  ${safe(node.id)}[\"${node.label.replace(/\"/g, "'")}\"]`), ...[...rig.edges].sort((a, b) => a.id.localeCompare(b.id)).map((edge) => `  ${safe(edge.source)} -->|${(edge.label ?? edge.kind).replace(/[|]/g, "/")}| ${safe(edge.target)}`)];
  return `${lines.join("\n")}\n`;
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
  if (value.groups !== undefined && !Array.isArray(value.groups)) issue("groups", "must be an array");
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
  if (Array.isArray(value.groups)) {
    const groupIds = new Set<string>();
    for (const [index, group] of value.groups.entries()) {
      const path = `groups[${index}]`;
      if (!group || typeof group !== "object" || typeof group.id !== "string" || !group.id || typeof group.label !== "string" || typeof group.layer !== "string") { issue(path, "must contain id, label and layer"); continue; }
      if (groupIds.has(group.id)) issue(`${path}.id`, "must be unique"); else groupIds.add(group.id);
    }
    for (const [index, node] of value.nodes.entries()) if (node.group_id && !groupIds.has(node.group_id)) issue(`nodes[${index}].group_id`, "must reference an existing group");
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
