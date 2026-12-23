import type { Governance, PolicyFinding, Rig, RigDiff, RigEdge, RigNode } from "@showmyrig/core";

export interface PromptInput { ist: Rig; soll: Rig; diff: RigDiff; governance?: Governance; findings?: PolicyFinding[] }
export type PromptFormat = "markdown" | "xml";
export type PromptKind = "full" | "snippet";

function safeText(value: string): string {
  return value.replace(/(?:bearer\s+|sk-[a-z0-9_-]{8,}|gh[pousr]_|AKIA[0-9A-Z]{8,}|eyJ[a-z0-9_-]+\.[a-z0-9_-]+\.[a-z0-9_-]+)/gi, "[redacted]")
    .replace(/\b(?:\d{1,3}\.){3}\d{1,3}\b/g, "[private-ip]")
    .replace(/\b[a-z0-9][a-z0-9.-]*\.(?:internal|local|lan|corp|home|intranet)\b/gi, "[private-host]");
}
function sortedNodes(rig: Rig): RigNode[] { return [...rig.nodes].sort((a, b) => a.id.localeCompare(b.id)); }
function sortedEdges(rig: Rig): RigEdge[] { return [...rig.edges].sort((a, b) => a.id.localeCompare(b.id)); }
function nodeLine(node: RigNode): string { return `- ${node.id} | ${safeText(node.label)} | type=${node.type} | layer=${node.layer} | privacy=${node.privacy_classification}${node.provider ? ` | provider=${safeText(node.provider)}` : ""}`; }
function edgeLine(edge: RigEdge): string { return `- ${edge.id}: ${edge.source} -[${edge.kind}${edge.protocol ? `/${edge.protocol}` : ""}]-> ${edge.target}`; }
function policyLines(governance: Governance): string[] { return [...governance.policies].sort((a, b) => a.id.localeCompare(b.id)).map((policy) => `- ${policy.id} | ${safeText(policy.name)} | status=${policy.status} | severity=${policy.severity}`); }
function rigSection(title: string, rig: Rig): string[] { return [`## ${title}`, `name: ${safeText(rig.meta.name)}`, `state: ${rig.meta.state}`, `mode: ${rig.meta.mode}`, "nodes:", ...sortedNodes(rig).map(nodeLine), "edges:", ...sortedEdges(rig).map(edgeLine)]; }
function deltaLines(input: PromptInput): string[] {
  const ist = new Map(input.ist.nodes.map((node) => [node.id, node]));
  const soll = new Map(input.soll.nodes.map((node) => [node.id, node]));
  const lines = ["## Exact delta", "added:"];
  for (const id of input.diff.added) lines.push(`- ${nodeLine(soll.get(id)!)}`);
  lines.push("modified:");
  for (const id of input.diff.modified) lines.push(`- before: ${nodeLine(ist.get(id)!)}`, `  after: ${nodeLine(soll.get(id)!)}`);
  lines.push("removed:");
  for (const id of input.diff.removed) lines.push(`- ${nodeLine(ist.get(id)!)}`);
  return lines;
}
function governanceLines(governance: Governance): string[] { return ["## Governance guardrails", `owners: ${governance.owners.map(safeText).sort().join(", ") || "none"}`, `compliance-tags: ${governance.compliance_tags.map(safeText).sort().join(", ") || "none"}`, "policies:", ...policyLines(governance)]; }
function findingLines(findings: PolicyFinding[]): string[] { return ["## Policy findings", ...(findings.length ? [...findings].sort((a, b) => a.id.localeCompare(b.id)).map((finding) => `- ${finding.id} | ${finding.severity} | ${finding.rule} | ${safeText(finding.message)}`) : ["- none"])]; }
function compileMarkdown(input: PromptInput, kind: PromptKind): string {
  const governance = input.governance ?? input.soll.governance;
  const lines = kind === "snippet" ? ["<showmyrig-delta>", `privacy-mode: ${input.soll.meta.mode}`, `added: ${input.diff.added.join(", ") || "none"}`, `modified: ${input.diff.modified.join(", ") || "none"}`, `removed: ${input.diff.removed.join(", ") || "none"}`, "</showmyrig-delta>"] : ["# ShowMyRig execution prompt", "", "You are an infrastructure coding agent. Apply the exact architecture delta below.", `Privacy mode: ${input.soll.meta.mode}`, "", ...rigSection("IST architecture", input.ist), "", ...rigSection("SOLL architecture", input.soll), "", ...deltaLines(input), "", governanceLines(governance), "", findingLines(input.findings ?? []), "", "## Execution protocol", "1. Inspect the repository and existing deployment boundaries before changing files.", "2. Implement only the listed delta; preserve unrelated behavior.", "3. Validate each change with focused tests and report unresolved dependencies.", "4. Never invent credentials, endpoints, ownership or successful runtime state.", "", "## Acceptance criteria", "- Every added and modified component is implemented or explicitly reported as blocked.", "- Removed components have no remaining active references.", "- Governance policies are checked and violations are reported.", "- No private values are emitted when privacy mode is public."];
  return lines.join("\n").replace(/\n{3,}/g, "\n\n").trim() + "\n";
}
function xmlEscape(text: string): string { return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
function compileXml(input: PromptInput): string {
  const governance = input.governance ?? input.soll.governance;
  const nodeXml = (node: RigNode) => `<node id="${xmlEscape(node.id)}" type="${xmlEscape(node.type)}" layer="${xmlEscape(node.layer)}" privacy="${xmlEscape(node.privacy_classification)}">${xmlEscape(safeText(node.label))}</node>`;
  const edgeXml = (edge: RigEdge) => `<edge id="${xmlEscape(edge.id)}" source="${xmlEscape(edge.source)}" target="${xmlEscape(edge.target)}" kind="${xmlEscape(edge.kind)}"/>`;
  return [`<showmyrig-execution-prompt privacy-mode="${input.soll.meta.mode}">`, "  <mission>Apply the exact IST to SOLL architecture delta.</mission>", `  <ist name="${xmlEscape(safeText(input.ist.meta.name))}">${sortedNodes(input.ist).map(nodeXml).join("")}${sortedEdges(input.ist).map(edgeXml).join("")}</ist>`, `  <soll name="${xmlEscape(safeText(input.soll.meta.name))}">${sortedNodes(input.soll).map(nodeXml).join("")}${sortedEdges(input.soll).map(edgeXml).join("")}</soll>`, `  <delta><added>${input.diff.added.map((id) => `<id>${xmlEscape(id)}</id>`).join("")}</added><modified>${input.diff.modified.map((id) => `<id>${xmlEscape(id)}</id>`).join("")}</modified><removed>${input.diff.removed.map((id) => `<id>${xmlEscape(id)}</id>`).join("")}</removed></delta>`, `  <governance owners="${xmlEscape(governance.owners.map(safeText).sort().join(","))}">${policyLines(governance).map((line) => `<policy>${xmlEscape(line)}</policy>`).join("")}</governance>`, `  <policy-findings>${(input.findings ?? []).map((finding) => `<finding id="${xmlEscape(finding.id)}" severity="${finding.severity}">${xmlEscape(safeText(finding.message))}</finding>`).join("")}</policy-findings>`, "  <guardrail>Do not emit private values in public mode.</guardrail>", "</showmyrig-execution-prompt>", ""].join("\n");
}
export function compilePrompt(input: PromptInput, format: PromptFormat = "markdown", kind: PromptKind = "full"): string { return format === "xml" ? compileXml(input) : compileMarkdown(input, kind); }
export function compileFullPrompt(input: PromptInput, format: PromptFormat = "markdown"): string { return compilePrompt(input, format, "full"); }
export function compileSnippet(input: PromptInput): string { return compilePrompt(input, "markdown", "snippet"); }
