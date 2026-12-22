# ShowMyRig: Vereinfachte Architekturansicht

Datum: 2026-12-22

## Umfang

Die private HTML-Ansicht wurde aus Sicht eines neuen Betrachters geprüft. Schwerpunkt waren Architekturbilder, Software-Stücklisten (SBOM), Workflows sowie OpenClaw, Hermes und Skills.

## Befunde

- Die Startseite vermischte echte Workflows mit Zeitplänen und technischen Komponenten. Dadurch entstand „41 recorded components“, obwohl nur wenige benannte Automationen sichtbar waren.
- Technische Namen standen an erster Stelle. Ein Name wie `phoenix-rook-bridge-poll` erklärt keine Aufgabe.
- Skills und Werkzeuge waren vorhanden, aber nur über Beziehungslisten auffindbar.
- Die SBOM war an eine Infrastrukturansicht angehängt. Eine Stückliste braucht eine eigene, ruhige Sicht mit Komponente, Version, Quelle und vorhandenen Sicherheitsangaben.
- Für Architekturübersichten ist eine Staffelung sinnvoll: Systemübersicht, Container/Plattformen und erst danach Komponenten. Das entspricht dem C4-Modell; die ersten zwei Ebenen reichen oft aus.
- CycloneDX trennt Komponenten, Services, Abhängigkeiten, Vollständigkeit und Schwachstellen. Diese Informationen sollten nicht in einer einzigen Architekturkarte versteckt werden.

## Umgesetzte Änderungen

- Die Navigation konzentriert sich auf Startseite, Architektur, Agents & Skills, Workflows, Software & SBOM, Evidenz und Teilen.
- Die Startseite zählt Zeitpläne nicht mehr als eigenständige Workflows.
- Workflows erscheinen als verständliche Aufgabenkarten. Jede Karte zeigt Zweck, Start, Plattform, Agent und verwendete Skills/Werkzeuge.
- Technische Namen bleiben über Details erreichbar.
- OpenClaw und Hermes erscheinen als eigene Plattformgeschichten.
- Skills, Plugins, Werkzeuge und externe Tool-Dienste werden als sichtbare Fähigkeiten aufgelistet.
- SBOM und allgemeine Softwareinventur wurden in eine eigene Sicht verschoben.

## Einschränkung

Private Prompt- und Nachrichteninhalte werden weiterhin nicht eingelesen. Wenn eine Automation keine sichere Beschreibung liefert, zeigt die Ansicht diese Lücke offen an, statt eine Aufgabe zu erfinden.

## Quellen

- C4 Model: https://c4model.com/diagrams
- CycloneDX: https://cyclonedx.org/specification/overview/
- OpenClaw Docs: https://docs.openclaw.ai/
- Hermes Agent Docs: https://hermesagent.com/docs

## Validierung

Die Python-Tests laufen mit 29 erfolgreichen Tests. Ein Test benötigt Netzwerk-Sockets und wird in der Sandbox blockiert. Der DOM-Smoke-Test und die Berichtserzeugung laufen erfolgreich.

## Nächste Schritte

Die neue private HTML-Ansicht sollte jetzt im Browser geprüft werden. Danach ergänze ich fehlende Aufgabenbeschreibungen gezielt über sichere Metadaten. Bitte prüfe zuerst die Ansichten „Agents & skills“ und „Workflows“: Sind Zweck, Agent und Skill direkt verständlich?
