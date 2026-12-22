# Infrastructure adapter coverage (v0.4.0)

ShowMyRig is an offline inventory and architecture explorer, not a control plane or live monitoring system. Collect only explicitly authorized metadata. Engine and cluster credentials remain with their native clients; even read-only use of a Docker/Podman connection may require privileged engine access.

## Docker / Podman (experimental)

| Object | Metadata / relationship |
|---|---|
| Engine | Selected Docker context or Podman connection/local mode; optional user-declared matching Linux inventory |
| Containers | Name and allowlisted inspect state; full container IDs matched internally and represented by opaque IDs |
| Images | Listed image reference (one deterministically selected tag per full image ID), explicit container image-ID match |
| Networks | Listed name/driver, explicit inspect network-name reference only if unambiguous in the listing |
| Named volumes | Listed name/driver; references from inspect entries with mount type `volume` only |

No raw inspect dumps, command lines, environment, labels, bind mount paths, mount destinations, ports/IPs, network addresses, volume options or contents. The adapter does not invoke commands that start, stop, create, exec, pull, modify or delete anything. No Docker socket discovery. Select Docker via an explicit context, Podman via exactly one of local mode and a connection name. An operator-provided host alias asserts placement only.

Listing/inspection format support varies between engine versions. Unsupported or denied listing/inspection queries remain unknown or partial. Container collection defaults to 512 containers, capped at 2,000 with explicit override; selected IDs are inspected in batches of 32. Outputs exceeding 12 MB or 20,000 rows per request are not processed (size is checked after CLI capture). State is an observation from the engine's metadata, not a guarantee of workload health. Network references may be missing or ambiguous. Image tags can change. IDs and driver names are technical metadata and may remain sensitive; review exports. No live engine was contacted during development.

Reference: [Docker container ls](https://docs.docker.com/reference/cli/docker/container/ls/), [Docker inspect](https://docs.docker.com/reference/cli/docker/container/inspect/), [Podman container inspect](https://docs.podman.io/en/latest/markdown/podman-container-inspect.1.html).

## Kubernetes

Selected-field Go templates passed to `kubectl get`; each resource has a fixed template and no arbitrary user-supplied template. No raw object dump, Secret/ConfigMap resources, selector values, arbitrary labels, routes, commands, environment or IP addresses are exported. The native API may return full objects to kubectl itself; its formatted output exposes only selected fields. Ingress host names, TLS and path details are intentionally excluded.

| Reference | Basis |
|---|---|
| Namespace, node placement | API namespace and Pod nodeName, target included |
| Child → owner | Explicit supported apiVersion/kind/name and same-namespace UID match |
| Service → EndpointSlice | Standard service-name label; conflicting Service owner identity rejects association |
| EndpointSlice → Pod | Explicit same-namespace Pod targetRef UID matched to included Pod |
| Service → Pod | Direct reference projected from the verified Service/Slice/Pod associations (not packet tracing) |
| Ingress → Service | Explicit same-namespace default or rule backend service name |
| Pod → PVC → PV | Explicit claimName and PVC volumeName references, not mount/IO observation |
| Argo CD Application/AppProject → repository | Repository host/path from fixed `repoURL` fields; credentials, query strings and fragments are removed before inventory output |
| Cluster inventory | Metadata for ConfigMaps, Secret objects, ServiceAccounts, RBAC objects, CRDs, StorageClasses, ResourceQuotas and LimitRanges; data values and event text are excluded |

No matching by generated names or arbitrary selectors. Missing/denied/ambiguous targets create evidence gaps; external endpoints, unsupported owner kinds and cross-namespace backend targets are not linked. Endpoint condition/health is not evaluated. Readiness and runtime traffic cannot be inferred. Owner references and Pod targetRef UID values are used locally for matching and not exported. A snapshot is not atomic; UID checks address some identity-reuse risks but not concurrent topology changes.

Argo CD resources are optional CRDs. If they are installed and readable,
Applications become `gitops-application` objects and AppProjects become
`gitops-project` objects. Their repository references become separate
`repository` objects with `configured_from` or `allows_repository` links. The
collector never reads Secret resources or repository contents.

Default all namespaces; repeat `--namespace` up to ten times for scoped collection. Scoped mode deliberately skips cluster-wide nodes/PVs unless `--cluster-resources` is selected; namespace lookups are filtered to the selected names. API authorization failures are not bypassed. Use scoped read-only RBAC. Queries have a timeout; outputs exceeding 12 MB or 100,000 rows are not processed; collection caps of 50,000 objects / 250,000 reference rows mark coverage as partial. These limits are not a guarantee of low peak CLI memory use.

Reference: [Kubernetes owners and dependents](https://kubernetes.io/docs/concepts/overview/working-with-objects/owners-dependents/), [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/).

## UI and test scope

Topology paths traverse explicit recorded references up to five links per path, not assumed routing; only selected or included objects appear. Source-pair cards show recorded cross-snapshot relationships, not physical topology. Search and source filters narrow visible paths; display and traversal limits keep large inventories readable. This is not a full graph database, visual firewall tool, or network policy analysis. Synthetic test fixtures verify matching and rejection, privacy field selection and export round-trips. Actual Docker, Podman, kubectl/cluster and visual browser verification remain necessary.

## Local Git repositories

The repository collector accepts explicit local roots and records Git root,
current branch, sanitized remote host/path and bounded file-presence markers
for common workflow and deployment paths. It does not read source contents,
commit messages, diffs, credentials or working-tree payloads. Nested Git roots
are kept as separate candidates and duplicate canonical roots are removed.
