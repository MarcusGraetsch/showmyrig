# ShowMyRig – Erweiterung der Architektur-Erklärung

## Befund

Die vorherige Inventur zeigte Komponenten, erklärte aber zu wenig, wofür sie
da sind. Besonders Workflows, Dashboards, Kanban, Integrationen und externe
Hosting-Beziehungen waren nicht verständlich genug.

## Umgesetzte Änderungen

- OpenClaw- und Hermes-Workflows behalten sichere technische Namen, wenn diese
  keine sensiblen Inhalte enthalten.
- Workflow-Zwecke werden knapp aus belegten Agenten- und Zeitplandaten erklärt.
- Ein Architekturmarker-Sammler erkennt ausdrücklich ausgewählte Projekt- und
  Operationspfade für Dashboards, Kanban, Working Notes, n8n, GitLab, Keycloak,
  Telegram, Discord, OpenClaw, Hermes sowie systemd-Dienste und Zeitpläne.
- Die Startseite zeigt eine kurze „What happens here?“-Sektion.
- Alle Marker bleiben als dokumentiert oder konfiguriert gekennzeichnet; ein
  Dateiname beweist keinen laufenden Dienst oder eine aktive Verbindung.

## Ergebnis

Der private Bericht enthält 1.510 Objekte und 1.363 explizite Beziehungen.
Der Viewer läuft lokal auf Port 18765. Die vollständigen Detailansichten und
die Share-Auswahl bleiben erhalten.

## Offene Grenzen

Die Kubernetes-API-Server sind weiterhin nicht erreichbar. Daher fehlen noch
reale Clusterobjekte wie GitLab, n8n und Keycloak aus den laufenden Clustern.
Die lokalen Marker sind dafür dokumentierte Architekturhinweise, kein Ersatz
für eine erfolgreiche Clusterabfrage.

