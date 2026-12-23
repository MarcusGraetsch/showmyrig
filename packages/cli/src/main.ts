import { readFile } from "node:fs/promises";
import process from "node:process";
import { loadAll } from "js-yaml";
import { scanCompose, scanHermes, scanKubernetes, scanOpenClaw } from "./index.js";

async function main(argv: string[]): Promise<number> {
  const [command, kind, file] = argv;
  if (command !== "scan" || !kind || !file || !["compose", "kubernetes", "k8s", "openclaw", "hermes"].includes(kind)) {
    console.error("Usage: showmyrig scan <compose|kubernetes|openclaw|hermes> <config.yaml>"); return 2;
  }
  const text = await readFile(file, "utf8");
  const documents = loadAll(text);
  const rig = kind === "compose" ? scanCompose(documents[0], file) : kind === "openclaw" ? scanOpenClaw(documents[0], file) : kind === "hermes" ? scanHermes(documents[0], file) : scanKubernetes(documents, file);
  process.stdout.write(`${JSON.stringify(rig, null, 2)}\n`);
  return 0;
}
main(process.argv.slice(2)).then((code) => { process.exitCode = code; }).catch((error: unknown) => { console.error(error instanceof Error ? error.message : "Scan failed"); process.exitCode = 1; });
