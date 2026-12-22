# ShowMyRig: Klassische Architekturansichten

Datum: 2026-12-22

## Befund

Die reduzierte Übersicht zeigte Objekte, aber keine erkennbare Architektur. Es fehlten die üblichen Sichten aus Architekturwerkzeugen: Kontext, Struktur, Deployment und Ablauf.

## Umgesetzte Änderungen

ShowMyRig hat jetzt einen eigenen Bereich „Architecture“ mit vier Diagrammen:

- Systemkontext: externe Kanäle und Dienste, Agent-Plattformen sowie Agenten und Automationen.
- Anwendungsstruktur: Plattformen, Agenten, Skills, Modelle, Werkzeuge und Workflows mit den tatsächlich erfassten Beziehungen.
- Deployment: VM, Kubernetes, Container, Services, Dashboards und Websites mit belegten Platzierungsbeziehungen.
- Operativer Ablauf: Zeitplan, Workflow, Agent und Skill/Werkzeug als gerichtete Kette.

Die Diagramme verwenden klassische Boxen, Ebenen und Pfeile. Ein Pfeil wird nur gezeichnet, wenn die Inventur die Beziehung ausdrücklich belegt. Fehlende Beziehungen werden als Lücke angezeigt.

## Orientierung

Die Aufteilung folgt üblichen Architekturmustern. draw.io führt unter anderem Kontext-, Komponenten-, Deployment- und Aktivitätsdiagramme als getrennte Diagrammarten. ArchiMate beschreibt die Schichtung von Anwendung und Technologie als eigene Sicht.

## Validierung

Der DOM-Smoke-Test, die Python-Syntaxprüfung und die Berichtserzeugung laufen erfolgreich. Die neue private HTML-Ansicht läuft auf `127.0.0.1:18765`.

## Offen

Die Diagramme zeigen nur die aktuell belegten Beziehungen. Für echte zeitliche Reihenfolgen oder parallele Ausführung braucht die Sammlung zusätzliche Workflow-Schritte und Übergaben.

Bitte prüfe im Browser zuerst den Bereich „Architecture“ und danach einen einzelnen Job.
