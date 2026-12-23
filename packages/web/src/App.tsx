import { useMemo, useState } from "react";
import { Background, Controls, MiniMap, ReactFlow, type Node, type Edge } from "@xyflow/react";
import { diffRigs, evaluatePolicies, redactPublic, serializeGovernance, type Rig, type RigNode } from "@showmyrig/core";
import { compileFullPrompt, compileSnippet, type PromptFormat, type PromptKind } from "@showmyrig/prompt-compiler";
import { layoutWithElk } from "./layout";

const example = "/openclaw-rig.json";
const layers = ["infra", "platform", "network", "storage", "iam", "observability", "agent", "workflow", "data", "governance"] as const;

type ViewMode = "ist" | "soll" | "diff";
function toFlow(rig: Rig, visible: Set<string>, diff?: ReturnType<typeof diffRigs>): { nodes: Node[]; edges: Edge[] } {
  const status = (id: string) => diff?.added.includes(id) ? "added" : diff?.modified.includes(id) ? "modified" : diff?.removed.includes(id) ? "removed" : "unchanged";
  return {
    nodes: rig.nodes.filter((node) => visible.has(node.layer)).map((node) => { const state = status(node.id); return { id: node.id, position: node.position, data: { label: `${node.label}${diff ? ` · ${state}` : ""}`, type: node.type, layer: node.layer }, style: { borderColor: diff ? ({ added: "#34d399", modified: "#fbbf24", removed: "#f87171", unchanged: color(node.layer) } as Record<string, string>)[state] : color(node.layer), borderWidth: diff && state !== "unchanged" ? 3 : 2, borderRadius: 10, padding: 10, background: "#122033", color: "#e8f0f7", minWidth: 150 } }; }),
    edges: rig.edges.filter((edge) => visible.has(rig.nodes.find((node) => node.id === edge.source)?.layer ?? "") && visible.has(rig.nodes.find((node) => node.id === edge.target)?.layer ?? "")).map((edge) => ({ id: edge.id, source: edge.source, target: edge.target, label: edge.kind, animated: edge.kind === "inference" }))
  };
}
function color(layer: string): string { return ({ infra: "#60a5fa", platform: "#a78bfa", agent: "#34d399", workflow: "#fbbf24", data: "#f472b6" } as Record<string, string>)[layer] ?? "#94a3b8"; }
function emptyRig(): Rig { return { meta: { name: "Empty rig", schema_version: "1.0.0", mode: "private", state: "ist" }, nodes: [], edges: [], governance: { policies: [], owners: [], compliance_tags: [] } }; }

export function App() {
  const [ist, setIst] = useState<Rig>(emptyRig);
  const [soll, setSoll] = useState<Rig>(emptyRig);
  const [mode, setMode] = useState<ViewMode>("ist");
  const [promptOpen, setPromptOpen] = useState(false);
  const [promptKind, setPromptKind] = useState<PromptKind>("full");
  const [promptFormat, setPromptFormat] = useState<PromptFormat>("markdown");
  const [shareOpen, setShareOpen] = useState(false);
  const [shareApproved, setShareApproved] = useState(false);
  const [laidOutNodes, setLaidOutNodes] = useState<Node[] | undefined>();
  const [enabled, setEnabled] = useState(() => new Set<string>(layers));
  const [selected, setSelected] = useState<RigNode | undefined>();
  const diff = useMemo(() => diffRigs(ist, soll), [ist, soll]);
  const rig = mode === "ist" ? ist : soll;
  const flow = useMemo(() => toFlow(rig, enabled, mode === "diff" ? diff : undefined), [rig, enabled, mode, diff]);
  const publicPreview = useMemo(() => redactPublic(soll), [soll]);
  const findings = useMemo(() => evaluatePolicies(mode === "ist" ? ist : soll), [mode, ist, soll]);
  const prompt = useMemo(() => promptKind === "snippet" ? compileSnippet({ ist, soll, diff, findings }) : compileFullPrompt({ ist, soll, diff, findings }, promptFormat), [ist, soll, diff, findings, promptKind, promptFormat]);

  async function load(url: string) { const response = await fetch(url); const next = await response.json() as Rig; setIst(next); setSoll({ ...next, meta: { ...next.meta, state: "soll" }, nodes: next.nodes.map((node) => ({ ...node, attributes: { ...node.attributes }, position: { ...node.position } })), edges: next.edges.map((edge) => ({ ...edge })) }); setMode("ist"); setSelected(undefined); }
  function importFile(file: File | undefined) { if (!file) return; const reader = new FileReader(); reader.onload = () => { const next = JSON.parse(String(reader.result)) as Rig; setIst(next); setSoll({ ...next, meta: { ...next.meta, state: "soll" } }); setMode("ist"); }; reader.readAsText(file); }
  function forkSoll() { setSoll({ ...ist, meta: { ...ist.meta, state: "soll" }, nodes: ist.nodes.map((node) => ({ ...node, attributes: { ...node.attributes }, position: { ...node.position } })), edges: ist.edges.map((edge) => ({ ...edge })) }); setMode("soll"); }
  function updateSelectedLabel(label: string) { if (!selected || mode !== "soll") return; setSoll((current) => ({ ...current, nodes: current.nodes.map((node) => node.id === selected.id ? { ...node, label } : node) })); setSelected((current) => current ? { ...current, label } : current); }
  function addNode() { if (mode !== "soll") return; const id = `node-new-${soll.nodes.length + 1}`; const node: RigNode = { id, type: "generic_workload", label: "New component", layer: "platform", privacy_classification: "internal", position: { x: 80 + soll.nodes.length * 30, y: 300 } }; setSoll((current) => ({ ...current, nodes: [...current.nodes, node] })); setSelected(node); }
  function removeSelected() { if (!selected || mode !== "soll") return; setSoll((current) => ({ ...current, nodes: current.nodes.filter((node) => node.id !== selected.id), edges: current.edges.filter((edge) => edge.source !== selected.id && edge.target !== selected.id) })); setSelected(undefined); }
  async function copyPrompt() { await navigator.clipboard?.writeText(prompt); }
  function downloadPrompt() { const extension = promptKind === "snippet" || promptFormat === "markdown" ? "md" : "xml"; const blob = new Blob([prompt], { type: "text/plain;charset=utf-8" }); const url = URL.createObjectURL(blob); const link = document.createElement("a"); link.href = url; link.download = `showmyrig-${promptKind}.${extension}`; link.click(); URL.revokeObjectURL(url); }
  function downloadPublicRig() { if (!shareApproved) return; const blob = new Blob([JSON.stringify(publicPreview.rig, null, 2)], { type: "application/json" }); const url = URL.createObjectURL(blob); const link = document.createElement("a"); link.href = url; link.download = "showmyrig-public.json"; link.click(); URL.revokeObjectURL(url); }
  function downloadGovernance(format: "json" | "yaml") { const blob = new Blob([serializeGovernance(rig.governance, findings, format)], { type: "text/plain;charset=utf-8" }); const url = URL.createObjectURL(blob); const link = document.createElement("a"); link.href = url; link.download = `showmyrig-governance.${format}`; link.click(); URL.revokeObjectURL(url); }
  function toggle(layer: string) { setEnabled((current) => { const next = new Set(current); next.has(layer) ? next.delete(layer) : next.add(layer); return next; }); }
  async function autoLayout() { setLaidOutNodes(await layoutWithElk(flow.nodes, flow.edges)); }

  return <main className="app">
    <header><div><span className="eyebrow">LOCAL-FIRST ARCHITECTURE CANVAS</span><h1>ShowMyRig</h1><p>{rig.meta.name} · {mode.toUpperCase()} · {rig.meta.mode}</p></div><label className="import">Import Rig JSON<input type="file" accept="application/json,.json" onChange={(event) => importFile(event.target.files?.[0])} /></label></header>
    <section className="toolbar"><button onClick={() => load(example)}>Load OpenClaw example</button><button onClick={autoLayout}>Auto layout</button><button onClick={forkSoll}>Fork IST → SOLL</button><button className={mode === "diff" ? "active-tab" : ""} onClick={() => setMode("diff")}>Show diff</button><button onClick={() => setPromptOpen((open) => !open)}>Export prompt</button><button onClick={() => { setShareOpen((open) => !open); setShareApproved(false); }}>Public share review</button><span>{rig.nodes.length} nodes · {rig.edges.length} edges</span><span className={findings.length ? "risk-badge" : "safe-badge"}>{findings.length} policy findings</span>{mode === "soll" && <><button onClick={addNode}>+ Node</button><button onClick={removeSelected} disabled={!selected}>Remove selected</button></>}<div className="layers">{layers.map((layer) => <button className={enabled.has(layer) ? "layer active" : "layer"} key={layer} onClick={() => toggle(layer)}>{layer}</button>)}</div></section>
    {mode === "diff" && <div className="diff-summary"><b>IST → SOLL:</b><span className="added">+ {diff.added.length} added</span><span className="modified">~ {diff.modified.length} modified</span><span className="removed">− {diff.removed.length} removed</span><button onClick={() => setMode("soll")}>Edit SOLL</button></div>}
    {promptOpen && <section className="prompt-panel"><div className="prompt-head"><div><h2>AI-agent execution prompt</h2><p>Deterministically compiled from the current IST/SOLL model and diff.</p></div><div className="prompt-controls"><select value={promptKind} onChange={(event) => setPromptKind(event.target.value as PromptKind)}><option value="full">Full prompt</option><option value="snippet">Prompt snippet</option></select><select value={promptFormat} onChange={(event) => setPromptFormat(event.target.value as PromptFormat)} disabled={promptKind === "snippet"}><option value="markdown">Markdown</option><option value="xml">XML</option></select><button onClick={copyPrompt}>Copy</button><button onClick={downloadPrompt}>Download</button></div></div><pre className="prompt-preview">{prompt}</pre></section>}
    {shareOpen && <section className="prompt-panel share-panel"><div className="prompt-head"><div><h2>Public Share Review</h2><p>Private SOLL is projected into a new sanitized public document. Review every change before download.</p></div><div className="prompt-controls"><button disabled={!shareApproved} onClick={downloadPublicRig}>Download public JSON</button></div></div><div className="share-grid"><div><h3>Pre-share diff · {publicPreview.diff.length} changes</h3>{publicPreview.diff.length ? <div className="share-diff">{publicPreview.diff.map((change) => <div className="share-change" key={`${change.path}-${change.action}`}><code>{change.path}</code><span className="removed">{String(change.before)}</span><span>→</span><span className="added">{String(change.after)}</span><small>{change.action}</small></div>)}</div> : <p className="muted">No sensitive values detected.</p>}</div><div><h3>Public projection</h3><pre className="prompt-preview public-json">{JSON.stringify(publicPreview.rig, null, 2)}</pre></div></div><label className="review-check"><input type="checkbox" checked={shareApproved} onChange={(event) => setShareApproved(event.target.checked)} /> I reviewed the exact public projection and approve this export.</label></section>}
    <section className="workspace"><div className="canvas"><ReactFlow nodes={laidOutNodes ?? flow.nodes} edges={flow.edges} fitView onNodeClick={(_, node) => setSelected(rig.nodes.find((item) => item.id === node.id))}><Background /><Controls /><MiniMap /></ReactFlow></div><aside><h2>Node inspector</h2>{selected ? <><div className="node-title" style={{ borderColor: color(selected.layer) }}>{mode === "soll" ? <input value={selected.label} onChange={(event) => updateSelectedLabel(event.target.value)} /> : selected.label}</div><dl><dt>Type</dt><dd>{selected.type}</dd><dt>Layer</dt><dd>{selected.layer}</dd><dt>Provider</dt><dd>{selected.provider ?? "—"}</dd><dt>Privacy</dt><dd>{selected.privacy_classification}</dd></dl><pre>{JSON.stringify(selected.attributes ?? {}, null, 2)}</pre></> : <p className="muted">Select a node to inspect its canonical data.</p>}<section className="policy-panel"><div className="policy-head"><h2>Governance</h2><span><button onClick={() => downloadGovernance("json")}>JSON</button> <button onClick={() => downloadGovernance("yaml")}>YAML</button></span></div>{findings.length ? findings.map((finding) => <div className="finding" key={finding.id}><span className={`severity ${finding.severity}`}>{finding.severity}</span><b>{finding.rule}</b><p>{finding.message}</p></div>) : <p className="safe-text">No policy findings.</p>}</section></aside></section>
  </main>;
}
