# Security policy

ShowMyRig handles potentially sensitive technical inventories.

- Keep private snapshots and reports local; never commit them.
- Use authorized sources and read-only privileges for collectors.
- Never put credentials, raw configuration, logs, prompts, message contents or memory contents into the inventory.
- Shared snapshots must be built from new, minimal projections; do not share the private HTML.
- Review each selected field and the exact outgoing JSON before distribution.
- A selective snapshot is not a guaranteed anonymization or DLP solution, nor a security certification.
- The current prototype is not a supported production control plane.

## Reporting vulnerabilities

Please do not create a public issue containing credentials, actual system topology, exploit details or personal data. Use the repository owner's private reporting channel if available. If no private channel exists, open a minimal issue asking how to contact the maintainer, without sensitive details.

Confirmed security concerns should be accompanied by a small, reproducible **synthetic** fixture whenever possible.
