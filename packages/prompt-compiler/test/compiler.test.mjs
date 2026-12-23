import test from "node:test";
import assert from "node:assert/strict";
import { compileFullPrompt, compilePrompt, compileSnippet } from "../dist/index.js";
import { diffRigs } from "../../core/dist/index.js";
import fs from "node:fs";

const ist = JSON.parse(fs.readFileSync(new URL("../../../examples/openclaw-rig.json", import.meta.url), "utf8"));
const soll = structuredClone(ist);
soll.meta.state = "soll";
soll.nodes[1].label = "OpenClaw target";
soll.nodes.push({ id: "guardrail", type: "guardrail", label: "Strict guardrails", layer: "governance", privacy_classification: "internal", position: { x: 320, y: 240 } });
const input = { ist, soll, diff: diffRigs(ist, soll) };

test("full markdown prompt is deterministic and contains the exact delta", () => {
  const first = compileFullPrompt(input);
  assert.equal(first, compileFullPrompt(input));
  assert.match(first, /OpenClaw target/);
  assert.match(first, /added:[\s\S]*guardrail/);
  assert.match(first, /modified:[\s\S]*agent-openclaw/);
  assert.match(first, /Privacy mode: private/);
});

test("public XML prompt escapes content and masks private values", () => {
  const publicInput = structuredClone(input);
  publicInput.soll.meta.mode = "public";
  publicInput.soll.nodes[0].label = "<b>api.internal 10.1.2.3</b>";
  const output = compilePrompt(publicInput, "xml");
  assert.match(output, /privacy-mode="public"/);
  assert.match(output, /private-host/);
  assert.doesNotMatch(output, /10\.1\.2\.3|api\.internal/);
  assert.match(output, /&lt;b&gt;/);
});

test("snippet is compact and deterministic", () => {
  const snippet = compileSnippet(input);
  assert.match(snippet, /<showmyrig-delta>/);
  assert.match(snippet, /removed: none/);
  assert.equal(snippet, compileSnippet(input));
});
