# ShowMyRig

**Your infrastructure. Your agents. Your choice.**

Discover, visualize and selectively share AI-agent infrastructure: Linux hosts, Kubernetes clusters, runtimes, tools, models, skills, workflows and controls.

ShowMyRig is built for AI operators, agent builders, homelab enthusiasts, and the OpenClaw and Hermes communities. It is local-first. An operator can explore a private, already sanitized inventory and produce an independent, narrowly scoped HTML or JSON snapshot for colleagues or a community. No cloud account, backend or CDN is required.

## Quick start

Python 3.10+; the HTML browser interface has no external dependencies.

```bash
python3 -m showmyrig.build \
  --source agent-vm=examples/demo-vm.json \
  --source k8s=examples/demo-k8s.json \
  -o demo-local.html
```

Open the file in a browser. The included `demo.html` is a synthetic two-source example (39 objects and 60 explicit relationships).

Import your existing KATASTER-1 inventory:

```bash
python3 -m showmyrig.build --source agent-vm=/path/to/inventur -o private.local.html
```

Multiple machines and clusters use distinct aliases and stable IDs scoped to their source. Relationships across sources must be explicit, not inferred from equal names.

## Viewing your report

The HTML file is an independent offline application: open it directly in your browser. You can copy it to your laptop without a backend, network connection or external assets. Treat a private report as sensitive technical documentation.

### On a remote VM over an SSH tunnel

Run on the VM, from the checkout or after installing ShowMyRig:

```bash
python3 -m showmyrig.serve private.local.html --port 8765
```

On your own computer, in a separate terminal:

```bash
ssh -N -L 127.0.0.1:8765:127.0.0.1:8765 USER@YOUR_VM
```

Then open **http://127.0.0.1:8765/** in your browser. Stop the viewer and SSH tunnel when finished. The server binds to loopback only, serves exactly the selected report at `/`, and does not provide a directory listing, file uploads, editing, a REST API or remote authentication. Loopback is not an access-control boundary against other local processes/users. Do not expose private reports through a public reverse proxy or public port. SSH authentication and local machine security remain your responsibility. If you choose a different port, use the same port for the viewer, both sides of the tunnel and browser URL.

### Sharing / self-hosting

Use Share Studio to create an independent minimized HTML or JSON export. Review its exact contents before publishing it on a static web server or sending it to someone else. The recipient needs only the HTML and a browser. Use appropriate access controls if the content is not intended for public audiences.

The **Showcase** view contains four browser presentation pages: landscape, infrastructure, agents and workflows. A private report requires a deliberate local-preview action and remains marked as private; a shared report presents only its projected data. Showcase is not a redaction tool.

## Optional read-only metadata collection

Linux host:

```bash
python3 -m showmyrig.collect_linux --alias linux-lab --output linux.json
# Optional Debian/Ubuntu package and system-wide systemd unit-file metadata:
python3 -m showmyrig.collect_linux --alias linux-lab --packages --systemd --output linux-full.json
```

Kubernetes, only with an explicitly authorized context and scoped read-only RBAC:

```bash
python3 -m showmyrig.collect_k8s --alias cluster-lab --context YOUR_CONTEXT --output cluster.json
python3 -m showmyrig.build --source linux-lab=linux-full.json --source cluster-lab=cluster.json -o private.local.html
```

The Linux adapter queries basic OS and logical CPU/memory metadata; optional package and unit-file names and versions/enablement are not proof that a process is active. The Kubernetes adapter queries only selected fields and explicit references from namespaces, nodes, common workloads, pods, services, ingresses, EndpointSlices, PVCs and PVs. Ownership and endpoint Pod identities are matched against collected UIDs; no name-based owner guessing. Ingress/Service backend references do not establish that traffic is flowing.

For limited Kubernetes permissions or a namespace-specific report:

```bash
python3 -m showmyrig.collect_k8s --alias research --context YOUR_CONTEXT \
  --namespace research --namespace tools -o private-snapshots/cluster-research.json
```

With selected namespaces, cluster-wide nodes and persistent volumes are skipped by default; use `--cluster-resources` only with appropriate authorization. Neither raw Kubernetes objects nor Secret resources, environments, logs, IP addresses, Ingress hosts/paths or arbitrary labels are emitted.

### Docker and Podman (experimental)

Select a known authorized engine rather than automatically searching for Docker sockets or remote hosts. This is separate from collecting the Linux host:

```bash
mkdir -p private-snapshots
python3 -m showmyrig.collect_linux --alias rig-a -o private-snapshots/host.json
python3 -m showmyrig.collect_containers --alias containers-a --engine docker \
  --context default --host-source rig-a -o private-snapshots/docker.json
# Alternatively, for local Podman:
python3 -m showmyrig.collect_containers --alias containers-a --engine podman \
  --local --host-source rig-a -o private-snapshots/podman.json
python3 -m showmyrig.build --source rig-a=private-snapshots/host.json \
  --source containers-a=private-snapshots/docker.json -o private.local.html
```

Use the Podman output path instead of Docker's if you chose Podman. For remote Podman use `--context CONNECTION` instead of `--local`. `--host-source` is an optional operator assertion of the matching physical/virtual host inventory, not automatic detection. Do not assign a remote engine to the local collector host. Engine access can be privileged; use only authorized, trusted clients and contexts, without sudo or automatic access grants.

The collector uses fixed format templates to list containers, images, networks and named volumes and query explicit image IDs, network names and named-volume references from selected containers. It does not emit raw inspect output, IP addresses, bind-mount paths, mount destinations, environment variables, labels, commands or volume contents. See [Infrastructure adapter coverage](INFRASTRUCTURE-ADAPTERS.md) for precise support and validation limits.

### OpenClaw and Hermes (experimental)

Install the optional parsers for YAML and JSON5 (plain JSON works using the standard library):

```bash
python3 -m pip install -e '.[agents]'
```

Collect on the host that owns the explicitly selected homes. Do not copy raw configs to another machine:

```bash
mkdir -p private-snapshots
python3 -m showmyrig.collect_linux --alias rig-a --packages --systemd -o private-snapshots/host.json
python3 -m showmyrig.collect_agents \
  --openclaw-root "$HOME/.openclaw" \
  --hermes-root "$HOME/.hermes" \
  --codex-root "$HOME/.codex" \
  --claude-root "$HOME/.claude" \
  --host-source rig-a \
  -o private-snapshots/agents.json
python3 -m showmyrig.build \
  --source rig-a=private-snapshots/host.json \
  --source agents-a=private-snapshots/agents.json \
  -o private.local.html
```

Only pass roots that exist and which you are authorized to inspect. Use either platform alone if appropriate. Repeat `--hermes-root` for explicitly selected profile homes. OpenClaw skill directories in the home and its conventional workspace are inspected for file presence only; repeat `--openclaw-workspace PATH` for additional authorized workspaces. For OpenClaw automations, pass a dedicated, local, sanitized JSON jobs export (or legacy JSON jobs file) with `--openclaw-jobs-json PATH`. The collector does not run OpenClaw/Hermes commands, query gateways, open automation databases or read session histories. Hermes supports bounded reads of `config.yaml` and `cron/jobs.json`.

Codex and Claude Code homes are likewise selected explicitly. Their collector
records technical markers and allowlisted model/MCP names, but never exports
skill instructions, hook or command bodies, environment values, prompts,
conversations, memory or credentials.

A supplied host-source alias explicitly declares where the selected homes are located. It is not proof of running processes. Independently collect remote machines and clusters and use distinct source aliases. Never reuse a host alias for an unrelated machine.

See [Agent adapter coverage](AGENT-ADAPTERS.md) for precise support, limitations and the privacy boundary.

## Share Studio

1. Open a private HTML snapshot locally.
2. Select **Share Studio**.
3. Filter by source, object category and search, then explicitly check components, or replace the draft with a selection starter (infrastructure, agent stack, workflow objects). Starters do not enable names, fields or relationships.
4. Add optional public labels or disclose specific original fields and attributes.
5. Individually enable internal links. Optionally disclose a generic out-of-scope boundary; it never includes hidden identities or original counts.
6. Review public labels, properties and exact outgoing JSON, then explicitly confirm review.
7. Download the standalone shared HTML or the shared JSON.

The default projection is deliberately restrictive. A shared document uses new object IDs and source aliases; original names, purposes, versions, statuses and attributes are opt-in per object. Original inventory counts, source names, findings, evidence, timestamps, warnings, BOMs, raw data and unselected objects/links are not serialized into the exported document.

Shared JSON can be reopened locally:

```bash
python3 -m showmyrig.build --shared showmyrig-shared.json -o received.local.html
```

The HTML renderer embeds the projected JSON and static application code only, never the private rendered DOM. Both file formats identify themselves as a shared subset, not a complete or safety-certified architecture.

## Local repository metadata

Collect repository and GitOps markers from explicitly selected local roots:

```bash
python3 -m showmyrig.collect_repos \
  --root workspace=/path/to/workspace \
  --root projects=/path/to/projects \
  -o private-snapshots/repositories.json
```

The repository collector records repository identity, branch, sanitized remote
host/path and file-presence markers for workflows, Docker, Helm, Kustomize and
Argo-related paths. It does not read source files, commits, credentials or
repository contents.

Architecture markers from explicitly selected operations and project roots can
be collected separately:

```bash
python3 -m showmyrig.collect_architecture \
  --root operations=/path/to/operations \
  --root projects=/path/to/projects \
  -o private-snapshots/architecture.json
```

This records documented markers for services, schedules, dashboards, boards,
agent platforms, connectors, workflow engines, Git services, identity
providers and websites. A marker is evidence of a documented or configured
component, not proof that it is currently running or connected.

**Important:** this is data minimization, not guaranteed anonymization or DLP. Explicitly disclosed labels, topology and attributes may reidentify an environment or refer to hidden objects. Always review the exact export, and never distribute the private HTML. No secret values should enter the inventory in the first place.

## Architecture views

- System overview and evidence/collection coverage
- Topology: distributed source links, workload ownership, ingress/EndpointSlice/Pod references, image/network/storage bindings
- Deployment and distributed-source maps
- Network and data-flow relationships
- Agent platforms, agents, skills, plugins, models and tools
- Agent profiles with configured models, allowed skills and recorded uses
- Workflow swimlanes with explicit branching/control links, referenced agents, approval roles, modeled HITL and resource references
- Direct agent collaboration and automation bindings (triggers, configured agents/capabilities)
- Showcase presentation and selection starters
- Searchable inventories, repositories, supplemental CycloneDX BOMs
- Governance and resources where structured data exists
- Share Studio (independent HTML/JSON projection)

The application is a static offline snapshot, not live monitoring or a control plane. Visible diagram slices are limited to 20 nodes; search and detail views expose additional selected data. Groups are not automatically asserted deployment/trust boundaries. See [COLLECTION-CONTRACT.md](COLLECTION-CONTRACT.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). We welcome suggestions about architecture views, safe collector adapters, and privacy-preserving sharing patterns. Never attach a private infrastructure inventory to an issue.

## Development

```bash
python3 -m unittest discover -s tests -v
python3 -m showmyrig.build --source demo-vm=examples/demo-vm.json --source demo-k8s=examples/demo-k8s.json -o demo.html --force
node tests/test-workflow.cjs
node tests/test-share.cjs /tmp/share-test
node tests/smoke-ui.cjs demo.html
python3 -m showmyrig.build --shared /tmp/share-test.json -o /tmp/share-reimport.html
node tests/smoke-ui.cjs /tmp/share-reimport.html
```

The Node tests cover the pure share projection, generated source isolation and a DOM-contract smoke test. A real visual/playwright test is still required: Chromium was not executable in the development sandbox.

## Roadmap

- Expand and validate the experimental OpenClaw/Hermes adapters against real versioned deployments; add Codex and Claude Code metadata adapters.
- Validate Docker/Podman and Kubernetes adapters against actual versioned engines/clusters; expand runtime activity, network policy and resource metrics.
- Stable canonical model and JSON Schema, richer graph layout and versioned workflow discovery.
- Persisted owner-reviewed share presets, comparison, and SVG/PNG exports.
- Optional community gallery, with no central service prerequisite.
- Release CI, accessibility and security testing, English documentation.

**Repository hygiene:** only code, tests, documentation and synthetic examples belong in Git. Do not commit real inventory JSON, private HTML, shared snapshots, credentials or logs. This repository contains only synthetic examples; never push real deployment data. The project is in early development. A formal open-source license has not yet been selected.
