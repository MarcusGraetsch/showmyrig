import { readFile } from "node:fs/promises";
import process from "node:process";
import { loadAll } from "js-yaml";
import { writeFile } from "node:fs/promises";
import { redactPublic, validateRigDetailed, type Rig } from "@showmyrig/core";
import { scanCompose, scanHermes, scanKubernetes, scanOpenClaw } from "./index.js";

function options(args: string[]): { output?: string; diffOutput?: string; seed?: string; publicMode: boolean } {
  const result = { publicMode: false, output: undefined as string | undefined, diffOutput: undefined as string | undefined, seed: undefined as string | undefined };
  for (let index = 0; index < args.length; index += 1) {
    const arg = args[index];
    if (arg === "--public") result.publicMode = true;
    else if (arg === "--output") result.output = args[++index];
    else if (arg === "--diff-output") result.diffOutput = args[++index];
    else if (arg === "--seed") result.seed = args[++index];
  }
  return result;
}
async function emit(value: unknown, output?: string): Promise<void> {
  const text = `${JSON.stringify(value, null, 2)}\n`;
  if (output) await writeFile(output, text, { encoding: "utf8", flag: "wx" });
  else process.stdout.write(text);
}
function validRig(value: unknown): Rig {
  const issues = validateRigDetailed(value);
  if (issues.length) throw new Error(`Rig validation failed: ${issues.map((issue) => `${issue.path || "$"} ${issue.message}`).join("; ")}`);
  return value as Rig;
}
async function main(argv: string[]): Promise<number> {
  const command = argv[0];
  const kind = command === "scan" ? argv[1] : undefined;
  const file = command === "scan" ? argv[2] : argv[1];
  const rest = command === "scan" ? argv.slice(3) : argv.slice(2);
  if (!command || !file || (command === "scan" && !kind) || (command === "scan" && !["compose", "kubernetes", "k8s", "openclaw", "hermes"].includes(kind ?? ""))) {
    console.error("Usage: showmyrig scan <compose|kubernetes|openclaw|hermes> <config.yaml> [--public] [--output file] [--diff-output file] [--seed value]\n       showmyrig redact <rig.private.json> [--output file] [--diff-output file] [--seed value]"); return 2;
  }
  const config = options(rest);
  if (command === "redact") {
    const privateRig = validRig(JSON.parse(await readFile(file, "utf8")));
    const result = redactPublic(privateRig, config.seed);
    await emit(result.rig, config.output);
    if (config.diffOutput) await emit(result.diff, config.diffOutput);
    return 0;
  }
  const text = await readFile(file, "utf8");
  const documents = loadAll(text);
  const scanned = kind === "compose" ? scanCompose(documents[0], file) : kind === "openclaw" ? scanOpenClaw(documents[0], file) : kind === "hermes" ? scanHermes(documents[0], file) : scanKubernetes(documents, file);
  const privateRig = validRig(scanned);
  const result = config.publicMode ? redactPublic(privateRig, config.seed) : { rig: privateRig, diff: [] };
  await emit(result.rig, config.output);
  if (config.diffOutput) await emit(result.diff, config.diffOutput);
  return 0;
}
main(process.argv.slice(2)).then((code) => { process.exitCode = code; }).catch((error: unknown) => { console.error(error instanceof Error ? error.message : "Scan failed"); process.exitCode = 1; });
