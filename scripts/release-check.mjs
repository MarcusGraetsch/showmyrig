import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const read = (file) => JSON.parse(fs.readFileSync(path.join(root, file), "utf8"));
const rootPackage = read("package.json");
const packages = ["packages/core/package.json", "packages/cli/package.json", "packages/prompt-compiler/package.json", "packages/web/package.json"].map(read);
for (const pkg of packages) assert.equal(pkg.version, rootPackage.version, `${pkg.name} version mismatch`);
assert.equal(rootPackage.packageManager, "pnpm@9.15.0");
const changelog = fs.readFileSync(path.join(root, "CHANGELOG.md"), "utf8");
assert.match(changelog, new RegExp(`^## ${rootPackage.version.replaceAll(".", "\\.")}$`, "m"));
assert.ok(fs.existsSync(path.join(root, "pnpm-lock.yaml")));
console.log(`Release metadata valid for ${rootPackage.version}`);
