import type { Rig } from "@showmyrig/core";

export interface Scanner { readonly name: string; scan(input: unknown): Promise<Partial<Rig>>; }
export const scanners: Scanner[] = [];
