# SHOWMYRIG_SPEC.md – Umsetzungsstatus

**Stand:** 2026-12-23
**Release-Basis:** `v0.7.0` (Release-Vorbereitung, Tag/Push noch ausstehend)

## Zusammenfassung

Der zentrale Local-First-Workflow ist als funktionierender Prototyp vorhanden:

```text
Rig-Import -> Schema-/Runtime-Prüfung -> IST/SOLL-Diff -> Governance ->
Public-Redaction/Pre-Share-Review -> Markdown/XML-Agentenprompt
```

Die vollständige Spezifikation ist jedoch noch nicht umgesetzt. Besonders offen sind die vollständige interaktive Modellierung, Auto-Layout, Workflow-/RAG-Sichten, Exportformate und eine produktionsreife Redaction-/Scanner-Testmatrix.

## Statusmatrix

| Spezifikationsbereich | Status | Begründung |
|---|---|---|
| Local-First / Zero-Telemetry | Erledigt | Browser-/CLI-Berechnungen lokal, kein Backend und keine Tracking-SDKs. |
| Monorepo `core` / `cli` / `prompt-compiler` / `web` | Erledigt | Vier Packages, pnpm-Lockfile, Build-/Typecheck-/Test-Skripte und CI vorhanden. |
| Kanonisches `rig.schema.json` | Teilweise | Schema und Runtime-Validierung vorhanden; optionale Gruppen, `group_id`, Edge-Flows und Edge-Attribute ergänzt. Die Spec beschreibt zusätzlich eine reichere `meta.ist`/`meta.soll`-Struktur, die aktuell als `meta.state` modelliert ist. |
| IST-/SOLL-Fork und Node-Diff | Teilweise | Fork, Added/Modified/Removed und einfache SOLL-Edits vorhanden; vollständiger Edge-/Gruppen-/Layout-Diff fehlt. |
| Docker Compose Scanner | Teilweise | Services, Images und explizite `depends_on`-Kanten; Volumes, Networks, Env-Referenzen und Unsupported-Wrapper fehlen. |
| Kubernetes Scanner | Teilweise | YAML-Ressourcen, Replikas, Service-Typ und begrenzte Owner-Edges; keine vollständige Spec-Abdeckung, Selector-/UID-/Storage-/GitOps-Semantik fehlt. |
| OpenClaw-/Hermes-Importer | Teilweise | Strukturmarker, Namen, Provider und Versionen; keine versionsspezifische Config-Abdeckung und kein Laufzeit-/Unreachable-Modell. |
| Terraform-State-Import | Offen | Nicht implementiert. |
| Deterministische Redaction | Teilweise | Deterministische IDs, IP-/Host-/Secret-Masking, Pre-Share-Diff und eine Testmatrix für IPv4, IPv6, interne Hosts, Pfade, URLs, JWTs, Tokens und Tenant-IDs vorhanden; vollständige DLP-/Re-Identifikationsgarantie bleibt ausgeschlossen. |
| Public Share Review | Erledigt | Side-by-side-Diff, Bestätigung und Public-JSON-Download vorhanden. |
| Prompt Full-Prompt | Erledigt | Markdown/XML mit IST, SOLL, Delta, Governance, Findings, Guardrails und Akzeptanzkriterien. |
| Prompt Snippet | Teilweise | Deterministisches Delta-Snippet vorhanden; UI-/CLI-Scope-Selektion für `k8s`, `rag` und andere Teildomänen fehlt. |
| React-/xyflow-Canvas | Teilweise | Lokaler Canvas, Layer-Filter, Inspector, Node hinzufügen/entfernen und Label-Edit vorhanden. |
| ELKjs-/Dagre-Auto-Layout | Teilweise | ELKjs-Layered-Auto-Layout ist im Viewer verfügbar; Dagre, Gruppenlayout und persistierte Layout-Positionen fehlen noch. |
| Gruppen / Cluster / Infrastruktur-View | Teilweise | Gruppen mit `group_id`, Position/Größe und sichtbaren Canvas-Containern vorhanden; echtes Parent-/Child-Nesting und editierbare Gruppen fehlen noch. |
| Workflow-/Datenfluss-View | Teilweise | Eigener Workflow-View mit gerichteten Kanten, Sequenznummern sowie animierten Daten-/Tool-Flüssen; Swimlanes, Kontrollschritte und vollständige Workflow-Modelle fehlen noch. |
| RAG-Pattern-Erkennung | Teilweise | Core erkennt heuristisch Naive RAG, Hybrid RAG, CRAG, GraphRAG und Agentic RAG; Training/konfigurierbare Regeln und vollständige Kontrollflussanalyse fehlen noch. |
| Governance / Policy Checks | Teilweise | Versionierte Basisregeln und Web-Findings vorhanden; kein YAML-Regelwerk, kein Audit-Trail, keine Owner-/Review-Historie und keine vollständige Anti-Pattern-Abdeckung. |
| JSON-/YAML-Export | Teilweise | Rig-/Governance-nahe Ausgaben vorhanden; vollständiger schema-konformer Exportpfad aus jedem UI-Zustand fehlt. |
| Mermaid-Export | Teilweise | Deterministischer `flowchart TD`-Export und Web-Download vorhanden; komplexe Gruppen-/Workflow-Semantik fehlt noch. |
| SVG-/PNG-Export | Teilweise | Lokaler SVG-/PNG-Export aus dem sichtbaren Canvas vorhanden; Styling-Themes, große Graphen und pixelgenaue Dokumentexporte brauchen noch Härtung. |
| Browser-E2E | Teilweise | Sieben Chromium-/Playwright-Tests für IST/SOLL, Prompt/Public-Share, Workflow, Export-Dateiinhalte, mobilen Viewport, axe-core-Schweregrade und Keyboard-Fokus; weitere Browser-/Accessibility-Matrix bleibt möglich. |
| CI | Erledigt | GitHub-Actions-Workflow und lokaler `pnpm verify` vorhanden; der Remote-CI-Lauf wurde nicht separat beobachtet. |

## Wichtigste Abweichungen

1. Das aktuelle Schema ist eine belastbare Foundation, aber noch nicht der vollständige Spezifikationsvertrag für alle Infrastruktur-, Workflow-, MCP-, GitOps- und Governance-Felder.
2. Der Web-Viewer ist derzeit ein funktionierender Editor-Slice, keine vollständige draw.io-ähnliche Architektur- und Workflow-Anwendung.
3. Die Redaction ist deterministisch, aber noch keine nachgewiesene DLP-/Leakage-Garantie. Die Spec fordert dafür eine deutlich breitere automatisierte Testmatrix.
4. Mermaid, SVG, PNG, ELKjs/Dagre, RAG-Erkennung, Terraform und vollständige Workflow-Modellierung fehlen.

## Empfohlene Reihenfolge

1. Schema v1.1 mit vollständiger IST/SOLL-, Edge-, Flow-, Governance- und Export-Semantik.
2. Core-Redaction-Testmatrix für alle geforderten Leak-Klassen. (Grundmatrix erledigt; DLP-/Re-Identifikationsgrenzen bleiben.)
3. Web-Gruppenmodell und Workflow-/Datenfluss-Ansichten.
4. Mermaid/SVG/PNG-Exporte.
5. RAG-Pattern-Erkennung und Governance-Regeldateien.
6. Browser-E2E und anschließender Release `0.7.0`.
