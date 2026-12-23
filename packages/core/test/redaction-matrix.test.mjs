import test from "node:test";
import assert from "node:assert/strict";
import { redactPublic } from "../dist/index.js";

function fixture(attributes, label = "component") {
  return {
    meta: { name: "privacy fixture", schema_version: "1.0.0", mode: "private", state: "ist", privacy_seed: "matrix-seed" },
    nodes: [{ id: "private-node", type: "service", label, layer: "platform", privacy_classification: "internal", position: { x: 0, y: 0 }, attributes }],
    edges: [],
    governance: { policies: [], owners: ["test"], compliance_tags: [] }
  };
}

test("public redaction removes the required sensitive fixture classes", () => {
  const privateValues = [
    "10.20.30.40",
    "2001:db8:abcd:0012::1",
    "api.internal.example",
    "/srv/private/showmyrig/config.yaml",
    "https://api.internal.example/v1?tenant=private",
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ1c2VyIn0.signature",
    "ghp_exampleTokenValue123456789",
    "tenant-42"
  ];
  const result = redactPublic(fixture({ ip: privateValues[0], ipv6: privateValues[1], hostname: privateValues[2], path: privateValues[3], url: privateValues[4], jwt: privateValues[5], api_token: privateValues[6], tenant_id: privateValues[7] }, privateValues[2]), "matrix-seed");
  const output = JSON.stringify(result.rig);
  for (const value of privateValues) assert.equal(output.includes(value), false, `leaked ${value}`);
  assert.ok(result.diff.length >= privateValues.length);
});

test("same seed produces stable public identifiers and different seeds isolate mappings", () => {
  const source = fixture({ hostname: "node.internal" }, "node.internal");
  const first = redactPublic(source, "seed-a").rig;
  const repeat = redactPublic(source, "seed-a").rig;
  const other = redactPublic(source, "seed-b").rig;
  assert.deepEqual(first, repeat);
  assert.notEqual(first.nodes[0].id, other.nodes[0].id);
  assert.notEqual(first.nodes[0].label, other.nodes[0].label);
});

test("secret-classified nodes lose all attributes in public mode", () => {
  const source = fixture({ password: "never-export", internal_ip: "10.0.0.1" });
  source.nodes[0].privacy_classification = "secret";
  const result = redactPublic(source);
  assert.deepEqual(result.rig.nodes[0].attributes, {});
  assert.equal(JSON.stringify(result.rig).includes("never-export"), false);
});
