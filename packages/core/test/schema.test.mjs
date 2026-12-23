import test from "node:test";
import assert from "node:assert/strict";
import { redactPublic } from "../dist/index.js";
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
