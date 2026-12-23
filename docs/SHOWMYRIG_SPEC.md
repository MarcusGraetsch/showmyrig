ShowMyRig – Software Development & Architecture Specification (AI-Agent-Ready)
Repository: MarcusGraetsch/showmyrig (Bestehendes Repository – Ziel: Vollständiges Refactoring & Neuausrichtung)
Zielgruppe: Menschliche Entwickler, Software-Architekten sowie autonome KI-Coding-Agenten (Codex, Claude Code, OpenClaw, Hermes)
Zweck: Verbindliche Spezifikation für Architektur, Datenmodell, User Stories, UI/UX-Interaktion, AIDevOps-Workflow und Implementierungs-Governance für den systematischen Umbau von ShowMyRig.
1. Projektvision & Kernziele (Executive Context für KI-Agenten)
ShowMyRig ist ein modular aufgebautes Open-Source-Werkzeug zur Inventarisierung, Analyse, deklarativen Modellierung, interaktiven Visualisierung und Governance moderner Rechenumgebungen. Der funktionale Schwerpunkt liegt auf hybriden Infrastrukturen für autonome KI-Agentensysteme (AI Harnesses) und heterogenen Plattformen.
Status quo & Anlass des Umbaus: Das bestehende GitHub-Repository MarcusGraetsch/showmyrig liefert in seiner aktuellen Form noch keine belastbaren, konsistenten Ergebnisse. Anstelle von oberflächlichem Flickwerk (blindem Patching) erfolgt ein strukturierter, grundlegender Neuaufbau: Nach einem initialen Legacy-Audit wird die Codebasis entlang einer sauberen Monorepo-Zielarchitektur schrittweise refaktoriert und neu aufgestellt.
1.1 Kernaspekte der Systemidentität
Fokus auf KI-Agenten-Ökosysteme: Neben klassischen Plattform-Komponenten (Bare-Metal, Hypervisoren, Container, Kubernetes, eBPF-Netzwerke, Storage, IAM) priorisiert ShowMyRig moderne AI-Harness-Konfigurationen wie OpenClaw und Hermes, lokale Inferenz-Engines (vLLM, Ollama), GPU-Cluster-Topologien sowie komplexe RAG- und Multi-Agenten-Pipelines.
Dual-Mode-Prinzip (Public Share vs. Private Governance):
Public Share Mode (Sanitized): Exportierte Rigs werden deterministisch bereinigt. Hostnamen, RFC1918-IPs, Tenant-IDs, API-Keys, Pfade und interne Endpunkte werden durch konsistente Pseudonyme ersetzt, um das Teilen in Foren, Git-Repositories und Discord zu ermöglichen.
Private Mode (Full Detail & Governance): Lokale Ausführung mit Zugriff auf reale Netzwerktopologien, Secret-Verweise, Compliance-Metadaten, Policy-Audit-Status und GitOps-Verknüpfungen.
Interaktivität & deklarativer Canvas: Im Gegensatz zu statisch gerenderten Architekturdiagrammen bietet die Web-UI einen reaktiven Node-and-Edge-Canvas (auf Basis von React Flow und ELKjs). Anwender erfassen IST-Zustände automatisiert und entwerfen SOLL-Zustände interaktiv direkt im Canvas.
Von der Visualisierung zur Governance: Das kanonische Datenmodell fungiert als Single Source of Truth für Richtlinienüberprüfungen (z. B. Zero-Trust-Prüfungen, ungesicherte Inferenz-Endpunkte, fehlende Agenten-Guardrails) und erleichtert die systematische Architekturentwicklung.
AIDevOps-Prinzip (Human-on-Canvas → AI-Agent-Execution): ShowMyRig schließt den Kreislauf zwischen Systemanalyse, menschlicher Architekturmodellierung und agentischer Code-/Infrastruktur-Ausführung:
1. Crawl & Scan (IST): Autonome Scanner und Agenten crawlen die bestehende Umgebung und generieren den IST-Architekturgraphen.
2. Human Curation & Modeling (SOLL): Der Architekt arbeitet visuell auf dem Web-Canvas, korrigiert Topologien, modelliert Zielzustände (SOLL) und konfiguriert Governance-Richtlinien.
3. Prompt-first Export als Kernprodukt: Da der Bau oder Umbau in modernen Stacks durch KI-Coding-Agenten ausgeführt wird, ist das primäre Artefakt kein statisches Bild, sondern ein strukturierter Ausführungs-Prompt (Prompt-Bundle / Prompt-Snippet). Dieser verpackt IST, SOLL, exaktes Delta (Added/Modified/Removed), Guardrails und Akzeptanzkriterien maschinenlesbar und token-optimiert für LLMs.
2. Referenz-Architekturdomänen & offene Vorlagen
ShowMyRig strukturiert komplexe Infrastrukturen in sechs primäre Domänen. Jede Domäne definiert kanonische Entitäten und relationale Bindeglieder.

Domäne
Relevante Kernkomponenten & Schnittstellen
Modellierungsziel in ShowMyRig
Compute & Virtualisierung
KVM, QEMU, Proxmox, Docker, Podman, Kubernetes Control Plane (kube-apiserver, etcd, Controller) und Worker (kubelet, Container-Runtime).
Darstellung von Schachtelungen (Host → VM → Pod → Container) und Ressourcenlimits (vCPU, vRAM, GPU-Passthrough).
Networking & Security
eBPF, Cilium CNI, Hubble, Envoy Proxy, Service Meshes (Istio, Linkerd), Zero-Trust-Policies, WireGuard, mTLS.
Visualisierung von Traffic-Flüssen, eBPF-Tracing, Firewall-Grenzen, Ingress/Egress-Controllern und Mikrosegmentierung.
Storage & Datenbanken
Block Storage (Ceph, SAN), NFS/SMB (NAS), CSI-Treiber, PostgreSQL/MySQL (Replikation/Sharding), Qdrant, Milvus, Chroma, Neo4j.
Datenpersistenz, Volume-Mounts, Vektordatenbanken für Einbettungen und relationale/Graph-Topologien.
IAM & Observability
Keycloak, Authentik, OAuth2/OIDC, HashiCorp Vault, OpenTelemetry (Collector), Prometheus, Loki, Tempo, Grafana.
Identity-Flüsse, Service-Accounts, RBAC/ABAC-Rollen, Secret-Injektionen und Telemetrie-Pipelines.
KI-Infrastruktur & Harness
PCIe/NVLink-Topologien, InfiniBand, vLLM, TensorRT-LLM, OpenClaw Core, Hermes Agent Loops, MCP (Model Context Protocol).
Erfassung von Inferenz-Backends, Context-Windows, Tool-Call-Routen, Memory-Backends und Safety-Guardrails.
Workloads & Datenflüsse
Event Streams (Apache Kafka), Argo Workflows, Argo CD, Airflow, CI/CD-Runner, Multi-Agent-Orchestratoren (LangGraph, CrewAI).
Sequenzielle und azyklische gerichtete Graphen (DAGs), GitOps-Sync-Zustände und inter-operative Agentenkommunikation.

2.1 Taxonomie der RAG-Architekturmuster
ShowMyRig erkennt RAG-Konfigurationen und visualisiert deren Kontroll- und Datenfluss als standardisierte Muster:

RAG-Pattern
Kernkomponenten & Kontrollfluss
Typische Charakteristika & Schwachstellen
Naive RAG
Query → Embedding-Model → Vector DB (Top-K) → Kontext-Synthese → LLM.
Minimaler Aufwand, geringe Latenz; anfällig für Rauschen im Kontext und schwach bei exakten Bezeichnern/IDs.
Hybrid RAG
Query → Paralleler Vektor- & BM25-Index → Reciprocal Rank Fusion (RRF) → Cross-Encoder Reranker → LLM.
Hohe Treffsicherheit bei domänenspezifischen Begriffen; höherer Rechenaufwand im Retrieval-Schritt.
Corrective RAG (CRAG)
Query → Vector Retrieval → Confidence-Evaluator: Correct (Filter & Synthese), Ambiguous (Vektor + Web-Suche), Incorrect (Nur Web-Suche) → LLM.
Robust gegenüber Retrieval-Fehlern; benötigt verlässliche Evaluator-Logik und Fallback-Provider.
GraphRAG
Unstrukturierte Daten → Entity/Relation-Extraktion → Knowledge Graph + Vektoren → Community Detection / Graph-Traversal → LLM.
Stark bei Multi-Hop-Fragen und globalem Dokumentverständnis; hoher Vorverarbeitungs- und Indexierungsaufwand.
Agentic RAG
User Query → Router/Agent → Query Decomposition → Dynamische Tool-Auswahl → Iterative Reflektion & Retrieval → Evaluator Gate → Antwort.
Maximale Flexibilität für komplexe Rechercheaufgaben; höhere Latenz und potenzielles Risiko unendlicher Schleifen.

2.2 Offene Referenz-Architekturen & Standards
Die Implementierung orientiert sich an etablierten Industrie- und Open-Source-Referenzen:

CNCF End User Reference Architectures (Standardisierte Cloud-Native-Topologien)
CNCF Cloud Native Landscape (Kategorisierung von Plattform-Werkzeugen)
Kubernetes Documentation – Diagram Guide (Offizielle Ikonografie und Beziehungssemantik)
Canonical Kubernetes – Architecture Diagrams (Infrastruktur- und Control-Plane-Strukturen)
Cilium Official Documentation (eBPF-, Netzwerk- und Routing-Spezifikationen)
WSO2 Cloud Native Digital Enterprise Reference Architecture (GitHub) (Enterprise-Integrationsarchitektur)
3. Empfohlener Tech-Stack & Systemarchitektur
ShowMyRig folgt einem Local-First-, Privacy-First- und Offline-Capable-Ansatz. Es existieren keine zentralen Cloud-Zwangsdienste.


+---------------------------------------------------------------------------------------------------+
| CLI / Core Engine Layer (TypeScript / Node.js Workspace)                                          |
|                                                                                                   |
|  [ Discovery Plugins ]   [ Redaction & Policy ]   [ Prompt-Compiler Engine ]   [ Serializer ]     |
|  - Kubernetes (Client)   - Regex Sanitizer        - showmyrig-prompt-compiler  - JSON-Schema      |
|  - Docker Socket         - Deterministic Hashing  - Markdown/XML Prompt Bundler- Diff Generator   |
|  - OpenClaw/Hermes Conf  - Secret Classifier      - Modular Snippet Extractor  - YAML/Mermaid     |
+-------------------------------------------------+-------------------------------------------------+
                                                  | (rig.private.json / rig.public.json / prompts)
                                                  v
+---------------------------------------------------------------------------------------------------+
| Interactive Web-UI Layer (React 18+, TypeScript, Vite, Tailwind CSS)                             |
|                                                                                                   |
|  [ Canvas Subsystem ]           [ Inspector & Governance ]   [ AIDevOps Prompt Exporter ]  [ Store ]  |
|  - @xyflow/react (React Flow)   - Component Inspector Panel  - Full Execution Prompt Modal - Zustand |
|  - elkjs (Hierarchical Layout)  - Policy / Violation View    - Focused Sub-Prompt Copy      - Storage |
|  - dagre (Workflow Auto-Route)  - IST / SOLL Diff Overlay    - Agent Target Profile Selector- File API|
+---------------------------------------------------------------------------------------------------+

CLI & Discovery Engine (packages/cli, packages/core): Entwickelt in TypeScript (Node.js LTS), um Schema-Code direkt mit der UI zu teilen. Liest rein deklarative Konfigurationen (K8s API read-only, Kubeconfig, Docker Compose, openclaw.json, hermes.yaml) und serialisiert sie in das kanonische Format.
Redaction Engine (packages/core/redaction): Regelbasierte PII/Secret-Sanitization-Pipeline mit festem Seed zur deterministischen Pseudonymisierung (z. B. 192.168.1.42 wird zu node-alpha.internal.net).
Interaktive Web-UI (packages/web):
Framework: React 18+ mit Vite und TypeScript.
Canvas-Rendering: @xyflow/react (React Flow) für performante Node-and-Edge-Grafiken mit Custom-Nodes, Sub-Canvas-Gruppierungen und Minimap.
Auto-Layout: elkjs für orthogonale, hierarchische Infrastruktur-Graphen sowie dagre für sequenzielle Workflows.
Styling: Tailwind CSS mit semantischer Farbpalette.
AIDevOps Prompt-Compiler & Export Engine (packages/prompt-compiler): Spezialisiertes Kernmodul zur Generierung agentenbereiter Prompts. Es kompiliert das Quintupel (IST-Rig, SOLL-Rig, Diff, Governance-Regeln, Privacy-Modus) deterministisch in LLM-optimierte Markdown- und XML-Artefakte:
Full-Prompt Mode: Erzeugt einen in sich geschlossenen, autarken Ausführungs-Prompt inklusive Kontext, Schichten-Delta, Guardrails, Akzeptanzkriterien und DoD für autonome Coding-Agenten (Codex, Claude Code, OpenClaw).
Prompt-Fragment Mode: Liefert kompakte, modular zusammengestellte Teil-Prompts (z. B. Delta einer bestimmten K8s-Schicht, Tool-Definitionen für Agenten-Harnesses) zur nahtlosen Einbettung in bestehende AGENTS.md, CLAUDE.md oder Issue-Tracker.
Persistenz & Versionierung: Dateibasiert über versionierte JSON/YAML-Dateien im Quellcode-Repository (GitOps-kompatibel). Optional clientseitiges SQLite (Wasm) für lokale Historien-Snapshots.
4. Kanonisches Datenmodell (rig.schema.json)
Das nachfolgende JSON-Dokument definiert die Schnittstelle zwischen Scannern, Bereinigungs-Pipelines und Visualisierungs-Engines:

{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "meta": {
    "name": "Production AI Agent Rig",
    "version": "1.2.0",
    "mode": "private",
    "state": "ist",
    "timestamp": "2025-02-23T14:30:00Z",
    "schema_version": "1.0.0"
  },
  "nodes": [
    {
      "id": "node-k8s-cluster",
      "type": "k8s_cluster",
      "label": "AI Inference & Control Cluster",
      "layer": "platform",
      "provider": "bare-metal",
      "attributes": {
        "version": "v1.31.1",
        "cni": "cilium",
        "ebpf_enabled": true
      },
      "privacy_classification": "internal",
      "position": { "x": 100, "y": 150 }
    },
    {
      "id": "node-agent-openclaw",
      "type": "ai_harness",
      "label": "OpenClaw Execution Loop",
      "layer": "agent",
      "provider": "openclaw",
      "attributes": {
        "harness_version": "2.4.0",
        "context_window_tokens": 128000,
        "max_tool_iterations": 10,
        "guardrail_profile": "strict-enterprise"
      },
      "privacy_classification": "internal",
      "position": { "x": 420, "y": 150 }
    },
    {
      "id": "node-vllm-endpoint",
      "type": "llm_endpoint",
      "label": "vLLM Primary Inference",
      "layer": "infra",
      "provider": "self-hosted",
      "attributes": {
        "model": "Qwen/Qwen2.5-Coder-32B-Instruct",
        "gpu_accelerator": "NVIDIA RTX 4090 x2",
        "quantization": "AWQ",
        "internal_ip": "10.244.2.15"
      },
      "privacy_classification": "secret",
      "position": { "x": 420, "y": 380 }
    },
    {
      "id": "node-vector-qdrant",
      "type": "vector_db",
      "label": "Qdrant Knowledge Store",
      "layer": "platform",
      "provider": "qdrant",
      "attributes": {
        "collection": "codebase-embeddings",
        "dimensions": 1536,
        "distance": "Cosine"
      },
      "privacy_classification": "internal",
      "position": { "x": 750, "y": 260 }
    }
  ],
  "edges": [
    {
      "id": "edge-agent-to-vllm",
      "source": "node-agent-openclaw",
      "target": "node-vllm-endpoint",
      "kind": "http",
      "direction": "unidirectional",
      "label": "OpenAI-Compatible Chat API",
      "privacy_classification": "internal"
    },
    {
      "id": "edge-agent-to-qdrant",
      "source": "node-agent-openclaw",
      "target": "node-vector-qdrant",
      "kind": "grpc",
      "direction": "bidirectional",
      "label": "MCP Hybrid Search",
      "privacy_classification": "internal"
    }
  ],
  "governance": {
    "policies": [
      {
        "id": "pol-sec-01",
        "name": "Ensure Ingestion TLS",
        "status": "compliant",
        "severity": "high"
      },
      {
        "id": "pol-ai-02",
        "name": "Mandatory Agent Guardrails",
        "status": "compliant",
        "severity": "critical"
      }
    ],
    "compliance_tags": ["SOC2-Type-II", "EU-AI-Act-Ready"],
    "risks": [
      {
        "node_id": "node-vllm-endpoint",
        "description": "Inference endpoint lacking active mTLS termination",
        "level": "medium"
      }
    ],
    "owners": ["Platform Core Team", "AI Engineering"],
    "last_reviewed": "2025-02-20T10:00:00Z"
  }
}
5. User Stories & Akzeptanzkriterien (Umsetzungs-Backlog)
Epic A: Inventarisierung & Discovery
US-01: Auto-Discovery für lokale und hybride Umgebungen
Als Entwickler möchte ich meine lokalen OpenClaw- und Hermes-Agenten, Container und Modell-Endpunkte über ein CLI-Kommando inventarisieren, damit mein Setup ohne manuelles Zeichnen erfasst wird.

AC-01.1: Das CLI-Kommando showmyrig scan --local identifiziert aktive Docker-Container, Kubeconfigs und lokale Config-Pfade von OpenClaw/Hermes.
AC-01.2: Erkannte Komponenten werden gegen rig.schema.json validiert und als rig.private.json exportiert.
AC-01.3: Nicht erreichbare Endpunkte werden als state: unreachable mit Warnung im CLI-Log erfasst, ohne den Scan abzubrechen.
US-02: Infrastruktur-Manifest-Import
Als Cloud-Architekt möchte ich Kubernetes-Manifeste, Docker-Compose-Dateien und Terraform-State-Outputs importieren, damit bestehende Plattform-Stacks eingelesen werden.

AC-02.1: Der Parser extrahiert Services, Deployments, Pod-Specs, PersistentVolumeClaims und Netzwerktopologien aus K8s-YAMLs.
AC-02.2: Aus Docker-Compose-Dateien werden Services, Volumes, Netze und Umgebungsvariablen-Referenzen extrahiert.
AC-02.3: Nicht unterstützte Spezifikationen werden in einem generischen Node-Typ generic_workload gekapselt.
Epic B: Interaktive Web-UI – IT-Infrastruktur
US-03: Interaktiver Infrastruktur-Canvas
Als Architekt möchte ich ein flüssiges, interaktives Canvas bedienen (Zoom, Pan, Drag-and-Drop, Gruppierungen), um Systeme mit mehr als 100 Nodes übersichtlich zu analysieren.

AC-03.1: Der Canvas unterstützt stufenloses Zoomen (0.1x bis 2x) und Panning via @xyflow/react.
AC-03.2: Sub-Canvas-Gruppen stellen logische Grenzen dar (z. B. Kubernetes-Cluster umschließt Namespaces und Pods).
AC-03.3: Ein Klick auf „Auto Layout" ordnet Knoten hierarchisch via elkjs mit minimierten Kantenkreuzungen an.
US-04: Kontext-Inspector & Komponenten-Details
Als Plattform-Entwickler möchte ich bei Selektion einer Komponente alle Metadaten, Netzwerkports, Volumes und Sicherheitsmerkmale in einer Seitenleiste einsehen.

AC-04.1: Klick auf einen Node öffnet eine Sidebar mit Tabs für Konfiguration, Schnittstellen, Governance und Raw-JSON.
AC-04.2: Eingehende und ausgehende Kanten der ausgewählten Komponente werden im Canvas visuell hervorgehoben (Edge-Highlighting).
US-05: Schichten-Filter & Volltextsuche
Als Systemanalytiker möchte ich Ebenen (Infrastruktur, Netzwerk, Speicher, KI-Harness) ein- und ausblenden sowie nach Tags suchen können.

AC-05.1: Ein Layer-Menü blendet ausgewählte Ebenen (infra, platform, agent, workflow) flüssig ein oder aus.
AC-05.2: Die Suchleiste filtert Nodes in Echtzeit nach Label, Typ, Hostname oder Attribut-Schlüsselwerten.
Epic C: Interaktive Web-UI – Workflows, Datenflüsse & Agenten-Prozesse
US-06: Workflow- und Datenfluss-Visualisierung
Als KI-Engineer möchte ich sequenzielle Datenflüsse (ETL, GitOps-Sync, Inferenz-Calls) als gerichtete Pfade mit Schrittreihenfolge sehen.

AC-06.1: Kanten im Workflow-Modus unterstützen animierte Partikel-Dash-Arrays zur Darstellung aktiver Datenströme.
AC-06.2: Schrittabfolgen werden an Kanten mit aufsteigenden Nummern (z. B. [1] Retrieval, [2] Rerank, [3] Generation) visualisiert.
US-07: RAG- & Agenten-Muster-Erkennung
Als KI-Architekt möchte ich RAG-Architekturmuster automatisch klassifizieren und visuell kennzeichnen lassen.

AC-07.1: Die Visualisierungs-Engine analysiert Graphenstrukturen und vergibt Badges: Naive RAG, Hybrid RAG, CRAG, GraphRAG oder Agentic RAG.
AC-07.2: Agenten-Schleifen (Feedback-Loops mit Tools) werden visuell als Ringschlüsse hervorgehoben.
Epic D: IST- vs. SOLL-Architektur & Entwicklung
US-08: Branching & visueller IST/SOLL-Diff-Vergleich
Als Enterprise-Architekt möchte ich aus einem gescannten IST-Zustand einen editierbaren SOLL-Zustand abzweigen und Änderungen farblich visualisieren.

AC-08.1: Über eine Schaltfläche „Fork to SOLL" wird eine unabhängige Variante des Graphen angelegt.
AC-08.2: Im Diff-Modus werden hinzugefügte Komponenten grün (#10B981), geänderte gelb (#F59E0B) und gelöschte rot (#EF4444) dargestellt.
AC-08.3: Ein Diff-Report fasst alle Abweichungen in einer tabellarischen Übersicht zusammen.
US-09: Export für Dokumentation & Git
Als DevOps-Entwickler möchte ich Architekturen als SVG, PNG, Mermaid.js und versionierbares JSON/YAML exportieren.

AC-09.1: Vektorgerechter SVG-Export mit sauberen CSS-Styles für helle und dunkle Dokumente.
AC-09.2: Mermaid-Export erzeugt syntaktisch valides flowchart TD Markup.
AC-09.3: JSON/YAML-Export entspricht vollständig dem Schema rig.schema.json.
Epic E: Privacy, Redaction & Community-Sharing
US-10: Automatisierte Pseudonymisierung & Anonymisierung
Als OpenClaw-Nutzer möchte ich mein Rig per Knopfdruck für das öffentliche Teilen bereinigen, ohne vertrauliche Details offenzulegen.

AC-10.1: Umschalten in den „Public Mode" ersetzt alle privaten IPv4/IPv6-Adressen, Domainnamen, Hash-Secrets und API-Tokens durch deterministische Platzhalter (z. B. host-01.corp.internal → rig-node-alpha.net).
AC-10.2: Attribute mit der Einstufung privacy_classification: "secret" werden im Public-Export vollständig entfernt.
US-11: Pre-Share Diff & Freigabe-Inspektion
Als sicherheitsbewusster Anwender möchte ich vor dem Teilen ein Side-by-Side-Diff sehen und Werte gezielt überschreiben.

AC-11.1: Ein modaler Dialog vergleicht rig.private.json und rig.public.json vor dem Abspeichern.
AC-11.2: Einzelne Maskierungen können manuell per Toggle entsperrt oder zusätzlich geschwärzt werden.
Epic F: Governance, Security & Compliance
US-12: Richtlinienprüfungen & Risikoanalyse
Als Compliance-Officer möchte ich Architektur-Anti-Patterns und Sicherheitslücken automatisiert erkennen.

AC-12.1: Validierungsregeln prüfen: (a) Öffentliche Inferenz-Endpunkte ohne Autorisierung, (b) Agenten ohne definierte Guardrails, (c) Kanten über unsichere Protokolle (http:// im Produktivnetz).
AC-12.2: Verstöße werden mit Severity-Icons (Warning/Critical) am jeweiligen Node markiert.
US-13: Komponenten-Ownership & Audit-Trails
Als Teamleiter möchte ich Eigentümer, Freigabedaten und Compliance-Tags festlegen und auditieren können.

AC-13.1: Jedes Node-Element unterstützt die Felder owners, compliance_tags und last_reviewed.
AC-13.2: Filter ermöglichen das Auffinden aller Komponenten mit überfälligem Review-Datum (> 90 Tage).
Epic G: AIDevOps, Prompt-Export & Repository-Refactoring
US-14: IST/SOLL-Diff als KI-Agenten-Prompt exportieren
Als Cloud-/KI-Architekt möchte ich nach dem Modellieren von IST- und SOLL-Zustand per Knopfdruck einen vollständigen Ausführungs-Prompt generieren, um ihn direkt an autonome Coding-Agenten (Codex, Claude Code, OpenClaw, Hermes) zur automatisierten Umsetzung zu übergeben.

AC-14.1: Der Prompt-Compiler bündelt IST-Zustand, SOLL-Zustand, das exakte Delta (hinzugefügte, geänderte, entfernte Komponenten) sowie Governance-Prüfungen in ein strukturiertes Markdown/XML-Prompt-Bundle.
AC-14.2: Der generierte Prompt enthält klare Handlungsanweisungen, technische Guardrails, Ziel-Stacks und überprüfbare Akzeptanzkriterien für den Ziel-Agenten.
AC-14.3: Bei aktivem Public-Modus respektiert der Prompt-Compiler alle Maskierungsregeln und gibt niemals vertrauliche IPs, Secrets oder Domainnamen im Prompt aus.
US-15: Modulares Prompt-Snippet für bestehende Workflows
Als Entwickler möchte ich wahlweise nur ein kompaktes Prompt-Fragment einer Teildomäne kopieren können, um es flexibel in bestehende Prompts, Repositories oder Tickets einzubinden.

AC-15.1: Der Nutzer kann per UI-Selektion oder CLI-Flag (z. B. --scope=k8s oder --scope=rag) isolierte Teil-Prompts generieren.
AC-15.2: Das Snippet lässt sich mit einem Klick in die Zwischenablage kopieren und nahtlos in AGENTS.md oder GitHub Issues einfügen.
US-16: Repository-Refactoring & Legacy-Bestandsaufnahme
Als Projekt-Maintainer möchte ich das bestehende Repository MarcusGraetsch/showmyrig vor Schreibarbeiten systematisch auditieren, damit funktionierende Kernbestandteile gesichert und Altlasten gezielt entfernt werden.

AC-16.1: Eine strukturierte Matrix klassifiziert bestehende Dateien in Keep, Refactor und Remove.
AC-16.2: Die neue Monorepo-Struktur wird sauber aufgesetzt, ohne verwaiste Alt-Abhängigkeiten oder defekte Skripte zu übernehmen.
6. Umsetzungs-Roadmap für KI-Coding-Agenten


Phase
Fokus
Kern-Deliverables
Definition of Done (DoD)
Phase 0: Repository Audit & Clean Reset
Bestandsaufnahme & Bereinigung
• Systematisches Audit von MarcusGraetsch/showmyrig• Klassifikationsmatrix (Keep / Refactor / Remove)• Bereinigung veralteter Altlasten• Neues Monorepo-Scaffolding
Audit-Report liegt vor; sauberes pnpm-Monorepo-Grundgerüst ohne Altlasten initialisiert.
Phase 1: Core Foundation & Viewer
Monorepo-Setup & Visualisierung
• Monorepo-Pakete (core, cli, web, prompt-compiler)• JSON-Schema & TypeScript-Typen• React Flow Canvas mit Custom Nodes• ELKjs-Hierarchie-Layout
pnpm build fehlerfrei. 3 Beispieldatensätze (K8s, OpenClaw, RAG) laden und rendern hierarchisch im Browser.
Phase 2: Scanner & Redaction Engine
Discovery & Datenschutz
• CLI Scanner für Docker & K8s• OpenClaw/Hermes-Config-Parser• Deterministische Redaction-Pipeline• Pre-Share Diff Modal in UI
100 % Unit-Test-Abdeckung für Redaction Engine; Zero-Leakage von Secrets in Public-Testläufen nachgewiesen.
Phase 3: Workflows, Diff & AIDevOps Prompt-Compiler
Dynamik & Prompt-Synthese
• SOLL-Branching & visueller IST/SOLL-Diff• showmyrig-prompt-compiler Engine• Full-Prompt & Snippet-Export (Markdown/XML)• Side-by-Side Diff-Ansicht & Graph-RAG-Badges
Nutzer kann IST erfassen, SOLL bearbeiten und per 1-Klick einen validen, sofort ausführbaren Umbau-Prompt für Coding-Agenten exportieren.
Phase 4: Governance & Enterprise Sharing
Richtlinien & Exportformate
• Integrierte Regelprüfung (YAML-Rules)• Compliance-Badges & Filter• Exporte: Prompt-Bundle, SVG, PNG, Mermaid• Dokumentations-Generator
Regelwerk meldet mindestens 5 Standard-Anti-Patterns; Export-Mermaid- und Prompt-Dateien funktionieren fehlerfrei mit Ziel-Agenten.

7. Arbeitsanweisungen (Prompt-Hinweise) für Codex & KI-Agenten
Beim Bearbeiten von Code-Artefakten in diesem Repository sind folgende Richtlinien zwingend einzuhalten:

Local-First & Zero-Telemetry: Niemals externe SDKs einbinden, die Analysedaten, Nutzungsmetriken oder Graphen-Payloads an zentrale Server übertragen. Alle Berechnungen laufen im Browser oder in der lokalen Node.js-CLI.
Schema-First-Prinzip: Vor der Implementierung neuer Features oder visueller Attribute muss die Datei packages/core/src/schema/rig.schema.json angepasst und der Typen-Build (pnpm run generate:types) ausgeführt werden.
Deterministische Sanitization: Die Redaction Engine darf keinen Zufallscode ohne festen Seed verwenden. Identische sensible Strings müssen in einem Lauf konsistent zum identischen Token pseudonymisiert werden.
Architektonische Trennung:
packages/core: Enthält ausschließlich reine Schemata, Validatoren, Redaction-Algorithmen und mathematische Graph-Berechnungen (ohne DOM/React-Abhängigkeiten).
packages/cli: Verantwortlich für System-I/O, Dateisystemzugriff, Shell-Execution und Scanner.
packages/web: Verantwortlich für UI, State-Management, Canvas-Rendering und Benutzerinteraktion.
Keine ungetesteten Sanitization-Routinen: Für jede Regex-Änderung in der Redaction-Engine sind Test-Fixtures mit Testschlüsseln, JWTs, IPv4/IPv6-Adressen und internen Hostnamen in packages/core/tests/redaction.spec.ts anzulegen.

8. Codex Development Prompt für den Umbau von ShowMyRig
Kopiere diesen Prompt direkt in eine KI-Agenten-Sitzung (Codex, Claude Code, OpenClaw, Hermes), um das Refactoring im Repository MarcusGraetsch/showmyrig strukturiert und kontrolliert durchzuführen:

Du bist der leitende Software-Architekt und Senior Full-Stack-Engineer für das Projekt ShowMyRig.
Repository: MarcusGraetsch/showmyrig

KONTEXT & AUFTRAG:
Das bestehende Repository liefert bisher unzureichende Ergebnisse und muss grundlegend refaktoriert und neu strukturiert werden.
Führe KEINE unüberlegten Ad-hoc-Patches durch. Arbeite strikt nach dem AIDevOps-Prinzip:
"Crawl IST-Architektur -> Visual Human-on-Canvas Modeling (SOLL) -> Export von agentenbereiten Ausführungs-Prompts".

BEFOLGE EXAKT DIESEN DREISTUFIGEN ABLAUF:

SCHRITT 1: REPOSITORY-AUDIT & BESTANDSAUFNAHME (Phase 0)
- Untersuche den aktuellen Stand im Repository MarcusGraetsch/showmyrig.
- Erstelle eine prägnante Bestandsaufnahme mit drei Kategorien:
  1. KEEP: Wiederverwendbare Logik, Typen, Assets oder Konfigurationsansätze.
  2. REFACTOR: Komponenten, die modularisiert und an die neue Zielarchitektur angepasst werden müssen.
  3. REMOVE: Veraltetes, redundantes oder fehlerhaftes Material, das restlos gelöscht werden soll.
- Präsentiere diesen Audit-Report und warte auf Freigabe bzw. Bestätigung.

SCHRITT 2: ARCHITEKTUR- & REFACTORING-PLAN (Phasen 1 bis 3)
- Schlage die Monorepo-Struktur vor (pnpm Workspaces):
  * packages/core: rig.schema.json, Schema-Typen, deterministische Redaction-Engine, Diff-Logik.
  * packages/prompt-compiler: Kompilierung von (IST, SOLL, Diff, Governance) in Full-Prompt und Snippets.
  * packages/cli: Scanner für Docker, Kubernetes und AI-Harnesses (OpenClaw, Hermes).
  * packages/web: Vite, React 18+, @xyflow/react, elkjs, Zustand Store, AIDevOps Export Modal.
- Definiere die Migrationsschritte in kleinen, unabhängig testbaren Inkrementen.

SCHRITT 3: SCHRITTWEISE IMPLEMENTIERUNG & TESTING
- Nach Bestätigung: Baue zuerst packages/core mit robuster Testabdeckung (insb. Redaction & Schema).
- Implementiere packages/prompt-compiler mit deterministischem Markdown/XML-Prompt-Export.
- Implementiere packages/cli und packages/web sukzessive.
- Halte alle Commits atomar, sauber dokumentiert und stelle sicher, dass pnpm build und pnpm test durchlaufen.

Beginne jetzt mit SCHRITT 1: Führe das Audit des Repositories durch und liste die Bestandsaufnahme auf.
