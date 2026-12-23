import test from "node:test";
import assert from "node:assert/strict";
import { detectRagPatterns, evaluatePolicies, exportMermaid, redactPublic } from "../dist/index.js";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const schema = JSON.parse(fs.readFileSync(path.join(root, "packages/core/src/schema/rig.schema.json"), "utf8"));
const example = JSON.parse(fs.readFileSync(path.join(root, "examples/openclaw-rig.json"), "utf8"));

test("schema declares the canonical rig contract", () => {
  assert.equal(schema.$schema, "https://json-schema.org/draft/2020-12/schema");
  assert.deepEqual(schema.required, ["meta", "nodes", "edges", "governance"]);
  assert.equal(schema.properties.meta.properties.mode.enum.join(","), "private,public");
  assert.equal(schema.properties.meta.properties.state.enum.join(","), "ist,soll");
});

test("OpenClaw example has valid graph references and no secrets", () => {
  assert.equal(example.meta.schema_version, "1.0.0");
  const ids = new Set(example.nodes.map((node) => node.id));
  assert.equal(ids.size, example.nodes.length);
  for (const edge of example.edges) {
    assert.ok(ids.has(edge.source));
    assert.ok(ids.has(edge.target));
  }
  assert.doesNotMatch(JSON.stringify(example), /password|token|secret|BEGIN [A-Z ]+ KEY/i);
});

test("public redaction returns a pre-share diff with before and after values", () => {
  const rig = JSON.parse(fs.readFileSync(path.join(root, "examples/openclaw-rig.json"), "utf8"));
  rig.nodes[0].attributes = { internal_ip: "10.20.30.40", api_token: "secret-token" };
  rig.nodes[0].privacy_classification = "internal";
  const result = redactPublic(rig, "fixture-seed");
  assert.equal(result.rig.meta.mode, "public");
  assert.ok(result.diff.some((entry) => entry.path.endsWith("internal_ip") && entry.before === "10.20.30.40" && entry.after !== entry.before));
  assert.ok(result.diff.some((entry) => entry.path.endsWith("api_token") && entry.action === "masked"));
  assert.equal(JSON.stringify(result.rig).includes("secret-token"), false);
});

test("governance policies report deterministic infrastructure risks", () => {
  const rig = JSON.parse(fs.readFileSync(path.join(root, "examples/openclaw-rig.json"), "utf8"));
  rig.meta.mode = "public";
  rig.nodes[1].type = "ai_harness";
  rig.nodes[2].type = "llm_endpoint";
  rig.edges[1].protocol = "http";
  const findings = evaluatePolicies(rig);
  assert.ok(findings.some((finding) => finding.rule === "agent-guardrails-required" && finding.severity === "critical"));
  assert.ok(findings.some((finding) => finding.rule === "public-inference-auth"));
  assert.ok(findings.some((finding) => finding.rule === "no-insecure-http"));
  assert.deepEqual(findings.map((finding) => finding.id), [...findings].sort((a, b) => a.id.localeCompare(b.id)).map((finding) => finding.id));
});

test("all canonical example rigs satisfy the runtime contract", () => {
  for (const name of ["openclaw-rig.json", "hermes-rig.json", "k8s-rig.json", "rag-rig.json"]) {
    const rig = JSON.parse(fs.readFileSync(path.join(root, "examples", name), "utf8"));
    assert.deepEqual(rig.meta.schema_version, "1.0.0");
    assert.deepEqual(rig.nodes.map((node) => node.id).length, new Set(rig.nodes.map((node) => node.id)).size, name);
    for (const edge of rig.edges) {
      assert.ok(rig.nodes.some((node) => node.id === edge.source), `${name}: missing source`);
      assert.ok(rig.nodes.some((node) => node.id === edge.target), `${name}: missing target`);
    }
  }
});

test("RAG detection identifies the hybrid fixture and Mermaid export is stable", () => {
  const rig = JSON.parse(fs.readFileSync(path.join(root, "examples/rag-rig.json"), "utf8"));
  const patterns = detectRagPatterns(rig);
  assert.ok(patterns.some((match) => match.pattern === "hybrid-rag" && match.confidence === "high"));
  const mermaid = exportMermaid(rig);
  assert.match(mermaid, /^flowchart TD/);
  assert.match(mermaid, /query -->.*vector/);
  assert.equal(mermaid, exportMermaid(rig));
});
