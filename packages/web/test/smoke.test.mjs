import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
test("production web build is a self-contained offline shell", () => {
  const html = fs.readFileSync(path.join(root, "dist/index.html"), "utf8");
  assert.match(html, /<div id="root"><\/div>/);
  const assets = [...html.matchAll(/src="([^"]+\.js)"/g)].map((match) => match[1]);
  assert.ok(assets.length > 0);
  for (const asset of assets) assert.ok(fs.existsSync(path.join(root, "dist", asset.replace(/^\//, ""))), asset);
  assert.doesNotMatch(html, /https?:\/\/(?!localhost)/i);
});
