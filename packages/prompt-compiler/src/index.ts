import type { Rig, RigDiff } from "@showmyrig/core";

export interface PromptInput { ist: Rig; soll: Rig; diff: RigDiff; }
export function compileSnippet(input: PromptInput): string {
  return [`<showmyrig-delta>`, `added: ${input.diff.added.join(", ") || "none"}`, `modified: ${input.diff.modified.join(", ") || "none"}`, `removed: ${input.diff.removed.join(", ") || "none"}`, `privacy-mode: ${input.soll.meta.mode}`, `</showmyrig-delta>`].join("\n");
}
