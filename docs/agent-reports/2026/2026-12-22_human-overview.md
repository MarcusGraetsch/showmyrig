# ShowMyRig – Human Overview und Repository-Sicht

## Lagebild

Die vollständige private Inventur war für technische Nutzer brauchbar, aber
für eine schnelle menschliche Orientierung zu dicht. Die Startseite wurde
deshalb als einfache Übersicht neu aufgebaut.

## Umgesetzte Änderungen

- Neue Startansicht „At a glance“ mit vier Kernzahlen.
- Hauptbereiche werden als verständliche Karten mit wenigen Beispielen
  gezeigt.
- Wichtige explizite Verbindungen werden kompakt gelistet.
- Lücken und unbekannte Zustände erscheinen als Aufmerksamkeitshinweise.
- Detailansichten für Infrastruktur, Agenten, Workflows, Repositories und die
  vollständige Inventur bleiben direkt erreichbar.
- Neuer lokaler Repository-Sammler für Branches, bereinigte Remote-Ziele und
  Marker für Bereitstellung und Arbeitsabläufe ohne Datei- oder Commitinhalte.

## Validierung

29 Python-Tests liefen; 28 bestanden. Der einzige Fehler ist der bekannte
Sandbox-Fehler beim Öffnen eines Test-Sockets. Workflow-, Share-, DOM-Smoke-
und Syntaxprüfungen bestanden. Der private Bericht liefert lokal HTTP 200.

## Browserzugang

Der aktuelle private Bericht läuft auf `127.0.0.1:18765`. Der SSH-Tunnel nutzt
Port 6262 und Benutzer `vmops`.

## Nächste Schritte

Die Oberfläche sollte jetzt mit realen Anwendern geprüft werden. Danach folgen
gezielte Verbesserungen an Diagrammen, Workflow-Erklärung und dem Umgang mit
großen Inventuren. Die Cluster-Sammler können erneut laufen, sobald die
Kubernetes-API-Server erreichbar sind.

Bitte prüfe jetzt die neue Startseite und nenne mir die erste Stelle, die noch
zu technisch oder zu unübersichtlich wirkt.

Frage: Welche Stelle soll ich als Nächstes vereinfachen?

