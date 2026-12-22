# ShowMyRig – Real-World-Validierung

## Lagebild

ShowMyRig v0.5.0 wurde auf der VM in einem eigenen Repository und im Branch
`vm-validation` geprüft. Die KATASTER-Vorinventur wurde als eigener Quellbereich
eingebunden. Neue Ergebnisse wurden ausschließlich privat gespeichert.

## Befunde

### Erfolgreich

- Synthetische Demo: 39 Objekte und 60 Beziehungen.
- Workflow-, Share-, Reimport- und DOM-Smoke-Tests: bestanden.
- Linux-Sammler: 1 Host und 1.063 Paketobjekte.
- OpenClaw/Hermes-Sammler: 266 Metadatenobjekte, darunter 7 Agenten,
  211 Skills, 24 Plugins, 2 externe Werkzeug-Schnittstellen und 9 geplante Abläufe.
- Privater Bericht: 1.440 Objekte und 1.353 Beziehungen, DOM-Smoke-Test
  bestanden.
- Viewer-Schutz: Loopback-Bindung, falscher Host 403, falscher Pfad 404,
  Root-Aufruf 200, Sicherheits-Header vorhanden.

### Nicht verfügbar

- Docker antwortete auf die lesende Abfrage nicht erfolgreich.
- Podman antwortete im lokalen Modus nicht erfolgreich.
- Beide vorhandenen Kubernetes-Contexts lieferten keine erfolgreiche
  Namensraum-Abfrage. Es wurden deshalb keine Kubernetes-Daten übernommen.
- systemd-Daten blieben unbekannt.
- Eine echte visuelle Browserprüfung war nicht möglich: Chromium ist als Snap
  installiert und startet in der Root-Umgebung nicht. Der DOM-Smoke-Test ist
  kein Ersatz für eine visuelle Prüfung.

### Qualitäts- und Architekturprobleme

- Die KATASTER-Datei enthält 110 Objekte, aber keine expliziten Beziehungen in
  den Objektaufzeichnungen. 97 Objekte haben dokumentierte Lücken.
- Die Agenten-Erhebung beschreibt Konfiguration und Dateimarker, nicht Laufzeit,
  tatsächliche Nutzung, Gespräche oder erfolgreiche Übergaben.
- Codex- und Claude-Code-Sammler fehlen noch.
- Große Paketlisten können die Architekturansicht überladen. Die Begrenzung
  sichtbarer Diagrammteile auf 20 Knoten hilft, ersetzt aber keine bessere
  Gruppierung und Filterung.
- Die zehn Build-Warnungen müssen vor einer Veröffentlichung einzeln erklärt
  oder behoben werden.

## Umgesetzte Änderungen

- Separater Clone unter `/root/.openclaw/workspace/engineering/showmyrig`.
- Branch `vm-validation` angelegt.
- Orientierungs- und Validierungsberichte ergänzt.
- Keine produktiven Dienste, Container, Cluster oder Agenten verändert.
- Keine Abhängigkeiten installiert.

## Private Ergebnisse

Rohdaten und Bericht liegen außerhalb des Git-Repositories:

`/root/.openclaw/private/showmyrig-validation/2026-12-22/`

Der Viewer läuft nur lokal auf Port 18765, weil Port 8765 bereits durch Hermes
belegt ist. Auf dem eigenen Rechner lautet der SSH-Tunnel:

`ssh -N -L 127.0.0.1:18765:127.0.0.1:18765 USER@YOUR_VM`

Danach im Browser öffnen: `http://127.0.0.1:18765/`

## Nächste Schritte

1. Docker-/Podman-Zugriff und Kubernetes-Contexts außerhalb dieser Sandbox
   prüfen, ohne die Dienste zu verändern.
2. KATASTER-Beziehungen aus belegten Quellen neu modellieren, statt Diagramme
   als Beziehungen zu übernehmen.
3. Codex- und Claude-Code-Sammler nach demselben allowlistbasierten Muster
   ergänzen.
4. Paketansicht, Gruppierung und Workflow-Details an größeren Beständen testen.
5. Portkonfiguration des Viewers dokumentierbar machen, damit eine belegte
   Standardport-Situation sauber behandelt wird.

Welche Option soll ich als Nächstes verfolgen: Zugriffsprüfung für
Docker/Podman und Kubernetes oder fehlende Sammler und KATASTER-Beziehungen?

