# Agent adapter coverage (v0.3.0)

Experimental, metadata-only, selected local homes. This is not a runtime audit or an agent control plane.

| Input | Extracted metadata | Excluded |
|---|---|---|
| OpenClaw home / `openclaw.json` | Explicit agent IDs, default or per-agent model ID, explicit allowed skills, configured skill/plugin entry IDs and literal enabled flags, MCP server names | Credentials, environment, commands, endpoints, headers, prompts, arbitrary configuration and implicit agent defaults |
| OpenClaw home and explicitly selected workspace skill directories | Skill directory identifiers with regular SKILL.md marker files; plugin directory IDs with recognized manifest filenames | File contents, external workspace paths from config, symlink targets, inferred effective availability |
| Explicit OpenClaw jobs JSON | Generic numbered workflows, literal enablement, recognized cron/interval metadata, explicit known agent reference | Job names/IDs, prompts, payloads, delivery channels, destinations, one-time execution timestamps, logs, SQLite databases |
| Hermes profile home / `config.yaml` | Generic profile identity, configured model ID, MCP names, literal plugin enabled metadata where present | Identity/prompt text, auth files, environment, model endpoint or arguments, provider credentials |
| Hermes skills / plugins directories | Skill file markers (one nested category level supported), recognized plugin markers | Instructions and code; automatically discovering every profile |
| Hermes selected profile / `cron/jobs.json` | Generic numbered workflows, literal enabled flag, recognized schedule metadata, explicitly listed skills, owning profile context (not an asserted execution actor) | Prompts, scripts, delivery, logs, execution status and fabricated workflow steps |
| Codex / Claude Code selected home | Platform identity, bounded skill/plugin/hook/command markers, selected model ID and MCP server names from allowlisted JSON settings | Instructions, prompts, command bodies, hook bodies, environment values, credentials, chat, memory and runtime execution |

Platform/config schemas vary between releases. Missing, unsupported or unparsable sources are **unknown**, never proof of absence. Optional parser availability is recorded in coverage. Skill and plugin directory names are logical identifiers scoped to each selected home, not distinct physical installation instances; repeated names in that scope are represented together. Workflow ordinal IDs are snapshot-local and are **not** stable job identities across reorderings. Hermes homes are supplied in explicit order; profile IDs are local to that ordering. Codex and Claude Code homes must be passed explicitly with `--codex-root` and `--claude-root`; there is no automatic discovery across other users, machines or clusters.

Supported input shapes are conservative and incomplete; JSON5 and YAML require the optional `agents` dependencies. No CLI subprocesses, network requests or agent execution. Existing authorized configs can contain secrets: they are parsed **locally in memory** and only allowlisted metadata is written. Reads are capped at 4 MiB per file; scans and list processing are bounded. Child symlinks are not followed. Select trusted local directories, not files under concurrent adversarial modification. Technical identifiers can themselves contain sensitive data, so restricted patterns and heuristic redaction are not a guarantee of anonymity. Read and review the private JSON/HTML before selective sharing. Never commit actual snapshots.

Reference material for evolving platform schemas:

- [OpenClaw configuration](https://docs.openclaw.ai/gateway/configuration)
- [OpenClaw skills configuration](https://docs.openclaw.ai/tools/skills-config)
- [OpenClaw automation](https://docs.openclaw.ai/automation/cron-jobs)
- [Hermes Agent documentation](https://hermes-agent.nousresearch.com/docs/)
- [Hermes Agent repository](https://github.com/NousResearch/hermes-agent)

Validation: synthetic tests cover allowed/disabled metadata, secret-bearing ignored fields, explicit agent/host bindings, multiple Hermes homes, no-follow behavior, bounded parsing, unavailable config, and exclusive output creation. Actual deployment validation is still required. No live agent, remote host or Kubernetes cluster was contacted.
