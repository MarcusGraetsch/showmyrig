import { useMemo, useState } from "react";
import { Background, Controls, MiniMap, ReactFlow, type Node, type Edge } from "@xyflow/react";
import type { Rig, RigNode } from "@showmyrig/core";

const example = "/openclaw-rig.json";
const layers = ["infra", "platform", "network", "storage", "iam", "observability", "agent", "workflow", "data", "governance"] as const;

function toFlow(rig: Rig, visible: Set<string>): { nodes: Node[]; edges: Edge[] } {
  return {
    nodes: rig.nodes.filter((node) => visible.has(node.layer)).map((node) => ({ id: node.id, position: node.position, data: { label: node.label, type: node.type, layer: node.layer }, style: { borderColor: color(node.layer), borderWidth: 2, borderRadius: 10, padding: 10, background: "#122033", color: "#e8f0f7", minWidth: 150 } })),
    edges: rig.edges.filter((edge) => visible.has(rig.nodes.find((node) => node.id === edge.source)?.layer ?? "") && visible.has(rig.nodes.find((node) => node.id === edge.target)?.layer ?? "")).map((edge) => ({ id: edge.id, source: edge.source, target: edge.target, label: edge.kind, animated: edge.kind === "inference" }))
  };
}
function color(layer: string): string { return ({ infra: "#60a5fa", platform: "#a78bfa", agent: "#34d399", workflow: "#fbbf24", data: "#f472b6" } as Record<string, string>)[layer] ?? "#94a3b8"; }
function emptyRig(): Rig { return { meta: { name: "Empty rig", schema_version: "1.0.0", mode: "private", state: "ist" }, nodes: [], edges: [], governance: { policies: [], owners: [], compliance_tags: [] } }; }

export function App() {
  const [rig, setRig] = useState<Rig>(emptyRig);
  const [enabled, setEnabled] = useState(() => new Set<string>(layers));
  const [selected, setSelected] = useState<RigNode | undefined>();
  const flow = useMemo(() => toFlow(rig, enabled), [rig, enabled]);

  async function load(url: string) { const response = await fetch(url); setRig(await response.json() as Rig); setSelected(undefined); }
  function importFile(file: File | undefined) { if (!file) return; const reader = new FileReader(); reader.onload = () => setRig(JSON.parse(String(reader.result)) as Rig); reader.readAsText(file); }
  function toggle(layer: string) { setEnabled((current) => { const next = new Set(current); next.has(layer) ? next.delete(layer) : next.add(layer); return next; }); }

  return <main className="app">
    <header><div><span className="eyebrow">LOCAL-FIRST ARCHITECTURE CANVAS</span><h1>ShowMyRig</h1><p>{rig.meta.name} · {rig.meta.state.toUpperCase()} · {rig.meta.mode}</p></div><label className="import">Import Rig JSON<input type="file" accept="application/json,.json" onChange={(event) => importFile(event.target.files?.[0])} /></label></header>
    <section className="toolbar"><button onClick={() => load(example)}>Load OpenClaw example</button><span>{rig.nodes.length} nodes · {rig.edges.length} edges</span><div className="layers">{layers.map((layer) => <button className={enabled.has(layer) ? "layer active" : "layer"} key={layer} onClick={() => toggle(layer)}>{layer}</button>)}</div></section>
    <section className="workspace"><div className="canvas"><ReactFlow nodes={flow.nodes} edges={flow.edges} fitView onNodeClick={(_, node) => setSelected(rig.nodes.find((item) => item.id === node.id))}><Background /><Controls /><MiniMap /></ReactFlow></div><aside><h2>Node inspector</h2>{selected ? <><div className="node-title" style={{ borderColor: color(selected.layer) }}>{selected.label}</div><dl><dt>Type</dt><dd>{selected.type}</dd><dt>Layer</dt><dd>{selected.layer}</dd><dt>Provider</dt><dd>{selected.provider ?? "—"}</dd><dt>Privacy</dt><dd>{selected.privacy_classification}</dd></dl><pre>{JSON.stringify(selected.attributes ?? {}, null, 2)}</pre></> : <p className="muted">Select a node to inspect its canonical data.</p>}</aside></section>
  </main>;
}
