import test from "node:test";
import assert from "node:assert/strict";
import { scanCompose, scanKubernetes } from "../dist/index.js";

test("compose scanner creates stable services and explicit dependency edges", () => {
  const rig = scanCompose({ services: { api: { image: "example/api:1", depends_on: ["db"] }, db: { image: "postgres:16" } } }, "fixture");
  assert.deepEqual(rig.nodes.map((node) => node.id), ["fixture:service:api", "fixture:service:db"]);
  assert.equal(rig.edges[0].kind, "depends_on");
  assert.equal(rig.nodes[0].attributes?.image, "example/api:1");
});

test("kubernetes scanner never exports manifest values outside the allowlist", () => {
  const rig = scanKubernetes([{ kind: "Deployment", metadata: { name: "api", namespace: "apps", ownerReferences: [] }, spec: { replicas: 2, template: { spec: { containers: [{ env: [{ name: "TOKEN", value: "secret" }] }] } } } }, { kind: "Service", metadata: { name: "api", namespace: "apps" }, spec: { type: "ClusterIP" } }], "fixture");
  assert.equal(rig.nodes.length, 2);
  assert.equal(rig.nodes[0].attributes?.replicas, 2);
  assert.equal(JSON.stringify(rig).includes("secret"), false);
});
