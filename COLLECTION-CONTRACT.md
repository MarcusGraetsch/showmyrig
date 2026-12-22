# Collection and analysis contract

ShowMyRig separates observation, analysis and presentation.

The private inventory is the complete technical view available from the
explicitly authorized sources. Sharing is a separate, restrictive projection:
it must never be treated as the inventory itself. Completeness means technical
metadata, relationships, data-store metadata, workflow bindings and evidence;
it does not mean secret values, credentials, private keys, prompts, chat or
memory contents, logs, or document payloads.

```text
Linux / VMs / Bare metal   Kubernetes              Agent platforms
             |                 |                        |
             +-------- explicitly authorized adapters --+
                               |
                 sanitized inventory snapshots
                               |
                    evidence-backed analysis
                               |
               canonical objects + relationships
                               |
                  private HTML / Share Studio
                               |
                   selective public projection
```

## Input

The compatibility format is KATASTER-1, with `objekte`, `catalog_status`, `befunde`, and `erhoben_am`. `objects` is an alternative input key. The collector supplies already-sanitized technical metadata; a model may assist in interpretation but must not invent relationships.

```json
{
  "schema": "KATASTER-1",
  "erhoben_am": "2026-01-01T10:00:00+01:00",
  "objekte": [
    {
      "id": "research-agent",
      "typ": "agent",
      "name": "Research agent",
      "zweck": "Collect technical sources",
      "status": "konfiguriert",
      "beziehungen": [
        {"art":"nutzt","ziel":"search-skill","nachweis":"konfiguriert"},
        {"art":"schreibt","ziel":"knowledge-db","ziel_snapshot":"storage","nachweis":"beobachtet"}
      ],
      "belege": [
        {"nachweis":"konfiguriert","quelle":"local evidence","zeitpunkt":"2026-01-01T10:00:00+01:00"}
      ],
      "luecken": []
    },
    {"id":"search-skill","typ":"skill","name":"Source discovery","beziehungen":[]}
  ]
}
```

`ziel_snapshot` is an optional explicit source alias for a cross-snapshot relationship. If omitted, the target belongs to the same snapshot. Duplicate object IDs inside a source remain separate records but ambiguous target references are never guessed. The runtime compatibility vocabulary is retained for existing KATASTER exports; the user-facing interface is English.

## Identity and evidence

- IDs must be stable and unique within a source. Distinguish system-wide and user systemd units.
- Represent hosts, cluster, nodes, namespaces, workloads, runtimes, services and agents as separate entities. Do not confuse installed and running.
- Configuration relationships such as `allows_skill`, `configured_model`, `registered_with`, `configured_in`, `configured_for` and `configured_skill` do not imply execution. `located_on` is an explicit operator-supplied host association.
- `owned_by`, `backend_ref`, `has_endpoint_slice`, `uses_claim`, `bound_to`, `uses_image`, `attached_to` and `mounts_volume` are typed references, not proof of traffic, access or successful execution.
- Capture explicit directed relationships. If the target was not collected, record an evidence gap, not an invented edge.
- Do not merge sources by matching names. Assign source aliases intentionally.
- Distinguish documented, configured, observed, inferred and unknown. The renderer cannot verify the truth of input evidence.
- Model work steps and explicit starts/handoffs, not assumed time ordering. `on_success`, `on_failure`, `on_approval`, `on_rejection`, `assigned_to`, `delegates_to`, `approved_by` and `produces` are optional explicit relationship types; never infer them from names or a shared workflow. A modeled approval is not proof of a completed human decision.
- Swimlane dependency columns show topological layout ranks, not timestamps. Nodes in a cycle or its downstream dependencies are unranked; referenced agents are not proven executing actors.
- Supplemental CSV counts and CycloneDX components are separate from the canonical graph.

## Types

Infrastructure: vm, host, node, kubernetes-cluster, namespace, network, trust zone. Runtime: container runtime, container, workload, deployment, pod, service, package, image, operator. Agentic: platform, agent, skill, plugin, tool, mcp-server, model. Data: database, memory, external service. Flows: workflow, workflow step, trigger/schedule, HITL. Governance: roles, identities, guardrails. Supply chain: repositories, pipelines, artifacts.

The compatibility values are defined in `showmyrig/build.py`. The English aliases accepted by the current importer are partial; prefer the types implemented by its collectors.

## Export contract

`showmyrig-share-1` is a reduced model with independently generated IDs and source aliases, explicitly selected objects and links, and optional per-object allowlisted fields. No original counts or identity mapping. A generic optional outside-scope marker is synthetic and cannot disclose hidden cardinality or identity. Auxiliary private lists are always empty. The Python reimporter rejects unexpected fields and validates reference integrity. No hidden source is carried as a comment, CSS-hidden element, private object or original embedded JSON in HTML.

Full anonymization is not claimed: selected strings and relationship patterns may reveal information. Recipient should see only the actual shared projection and a clear subset warning.

## Adapter backlog

| Adapter | Current state / future metadata |
|---|---|
| Linux | Basic platform / logical CPU / memory; optional dpkg and systemd system unit-file status |
| Kubernetes | Explicit scoped field templates; workload, network, storage, policy, CRD and GitOps metadata with UID-verified references; Secret and ConfigMap values are excluded |
| Docker/Podman | Experimental explicit-engine metadata, container state, image IDs (matched internally), networks and named volumes; metrics/limits future work |
| Hermes/OpenClaw | Experimental selected-home metadata, explicit profile/agent, skill/plugin/MCP/model bindings and automation schedules; actual runtime activity, toolsets and approvals remain future work |
| Codex/Claude Code | Configured agents, tools, plugins, hooks and permissions |
| Git/IaC | Repository-to-build-to-deployment relationships; GitOps repository references are collected from supported Argo CD resources; explicit local project and operations markers add documented service, dashboard and workflow context |
| Observability | Bounded metrics and costs without prompts or message content |

No blind scans, credential reads, raw environment dumps, command-line capture, arbitrary code execution or secret resource exports. Collect only authorized sources and use read-only RBAC for Kubernetes.
