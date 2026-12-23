import type { Edge, Node } from "@xyflow/react";

const escape = (value: string) => value.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const width = (node: Node) => Number(node.style?.width ?? 180);
const height = (node: Node) => Number(node.style?.height ?? 60);
export function flowToSvg(nodes: Node[], edges: Edge[]): string {
  const visible = nodes.filter((node) => node.hidden !== true), byId = new Map(visible.map((node) => [node.id, node]));
  const maxX = Math.max(900, ...visible.map((node) => node.position.x + width(node) + 60)), maxY = Math.max(600, ...visible.map((node) => node.position.y + height(node) + 60));
  const edgeMarkup = edges.filter((edge) => byId.has(edge.source) && byId.has(edge.target)).map((edge) => { const source = byId.get(edge.source)!; const target = byId.get(edge.target)!; const x1 = source.position.x + width(source) / 2, y1 = source.position.y + height(source) / 2, x2 = target.position.x + width(target) / 2, y2 = target.position.y + height(target) / 2; return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#8ba8bd" stroke-width="2" marker-end="url(#arrow)"/><text x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 - 5}" fill="#9eb2c4" font-size="11" text-anchor="middle">${escape(String(edge.label ?? ""))}</text>`; }).join("");
  const nodeMarkup = visible.map((node) => `<g><rect x="${node.position.x}" y="${node.position.y}" width="${width(node)}" height="${height(node)}" rx="10" fill="#122033" stroke="${String(node.style?.borderColor ?? "#94a3b8")}" stroke-width="2"/><text x="${node.position.x + 12}" y="${node.position.y + 25}" fill="#e8f0f7" font-size="13">${escape(String(node.data?.label ?? node.id))}</text></g>`).join("");
  return `<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="${maxX}" height="${maxY}" viewBox="0 0 ${maxX} ${maxY}"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#8ba8bd"/></marker></defs><rect width="100%" height="100%" fill="#08111d"/>${edgeMarkup}${nodeMarkup}</svg>`;
}
export function downloadText(name: string, text: string, type = "image/svg+xml") { const url = URL.createObjectURL(new Blob([text], { type })); const link = document.createElement("a"); link.href = url; link.download = name; link.click(); URL.revokeObjectURL(url); }
export function downloadPng(name: string, svg: string, width = 1400, height = 900) {
  const image = new Image(); const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
  image.onload = () => { const canvas = document.createElement("canvas"); canvas.width = width; canvas.height = height; const context = canvas.getContext("2d"); if (!context) return; context.fillStyle = "#08111d"; context.fillRect(0, 0, width, height); context.drawImage(image, 0, 0, width, height); URL.revokeObjectURL(url); const link = document.createElement("a"); link.href = canvas.toDataURL("image/png"); link.download = name; link.click(); };
  image.src = url;
}
