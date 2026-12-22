# ShowMyRig: Architecture Canvas

Datum: 2026-12-22

## Anlass

Die vorherige Ansicht hatte einzelne Karten und Detaildiagramme, aber keine zusammenhängende Architekturkarte. Dadurch war nicht erkennbar, welche Bereiche zusammengehören.

## Umsetzung

Der Bereich „Architecture“ beginnt jetzt mit einem eigenen Architecture Canvas. Er gruppiert die wichtigsten erfassten Elemente in fünf Zonen:

- Kanäle und externe Systeme
- Agent-Plattformen
- Skills, Werkzeuge, Modelle und Daten
- Automationen
- Deployment auf VM, Kubernetes und Services

Die Zonen verwenden Boxen, Ebenen und gerichtete Pfeile wie klassische Architekturdiagramme. Ein Pfeil erscheint nur bei einer explizit erfassten Beziehung. Die Karte zeigt bewusst nur die wichtigsten Objekte. Die vollständigen Detailansichten bleiben darunter verfügbar.

## Validierung

Die private HTML-Datei wurde direkt mit dem DOM-Test geprüft. Der Viewer läuft auf `127.0.0.1:18765`.

## Einschränkung

Die Karte kann nur vorhandene Beziehungen zeichnen. Wo der Collector keine Übergabe, Abhängigkeit oder Platzierung belegen konnte, bleibt die Verbindung offen.

Bitte prüfe im Browser zuerst den neuen Architecture Canvas und danach die Ablaufansicht darunter: Sind die wichtigsten Bereiche und Pfeile auf den ersten Blick verständlich?
