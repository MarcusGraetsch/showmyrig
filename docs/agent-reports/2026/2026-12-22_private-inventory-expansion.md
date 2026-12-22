# ShowMyRig – Erweiterung der privaten Inventur

## Lagebild

Die private Inventur wurde als vollständige technische Sicht präzisiert. Die
spätere Veröffentlichung bleibt eine getrennte, restriktive Auswahl.

## Umgesetzte Änderungen

- Argo-CD-Applications und AppProjects werden als eigene Objekte erfasst.
- Repository-Beziehungen werden als `configured_from` und
  `allows_repository` modelliert.
- Repository-URLs werden auf Host und Pfad reduziert. Zugangsdaten,
  Query-Parameter und Fragmente werden nicht gespeichert.
- Kubernetes erfasst zusätzlich CRDs, ConfigMap-/Secret-Metadaten,
  ServiceAccounts, RBAC, StorageClasses, Quotas und LimitRanges.
- Share Studio kennt die neuen Objekt- und Beziehungstypen.
- Synthetische Tests decken Argo-CD-Repository-Beziehungen und die
  Geheimnisgrenze ab.

## Sicherheitsgrenze

„Vollständig“ bedeutet technische Metadaten, Beziehungen, Datenablagen,
Workflows und Belege. Es bedeutet nicht Secret-Werte, Zugangsdaten, private
Schlüssel, Prompts, Chat-/Memory-Inhalte, Logs oder Dokumentinhalte.

## Validierung

Die Kubernetes-, Build-, Workflow-, Share-, DOM-Smoke- und Syntaxprüfungen
bestanden. Der bekannte Socket-Test bleibt in der Sandbox blockiert.

## Offene Punkte

Die reale Prüfung der Kubernetes-CRDs und Argo-CD-Daten ist offen, weil die
beiden API-Server derzeit nicht erreichbar sind. Codex- und Claude-Code-
Sammler sowie weitere GitOps- und Datenbankquellen folgen als nächste Pakete.

