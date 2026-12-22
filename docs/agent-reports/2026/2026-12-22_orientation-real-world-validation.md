# ShowMyRig – Orientierung und Sicherheitsplan

## Lagebild

ShowMyRig arbeitet lokal und erzeugt statische Offline-Berichte. Die Sammler
sind ausdrücklich opt-in. Linux, Docker/Podman, Kubernetes sowie OpenClaw und
Hermes werden getrennt in KATASTER-1-Ergebnisdateien überführt.

Der lokale Clone war nicht vorhanden und wurde deshalb separat unter
`/root/.openclaw/workspace/engineering/showmyrig` angelegt. Der OpenClaw-
Workspace enthält bereits uncommittete Änderungen und wird nicht als
Arbeitskopie für ShowMyRig verwendet.

## Befunde

### Projektzustand

- README, COLLECTION-CONTRACT, CHANGELOG, Sammler-Dokumentation, Security-
  Hinweise und Tests wurden gelesen.
- Der Branch `vm-validation` wurde aus dem unveränderten v0.5.0-Stand angelegt.
- Die synthetische Demo erzeugt 39 Objekte und 60 explizite Beziehungen.
- Share-Projection, Reimport und DOM-Smoke-Test bestehen.

### KATASTER-Basis

`inventur/inventar.json` ist KATASTER-1 und enthält 110 Objekte aus zehn
Typen. In den Objekten sind keine Beziehungen hinterlegt; bei 97 sind
Lücken markiert. Die Datei ist als Vorinventur brauchbar, aber kein
vollständiger Architekturgraph. Diagramme werden gegen neue Belege geprüft,
nicht automatisch als Wahrheit übernommen.

### Testumgebung

Die Python-Tests bestanden bis auf den Test für einen lokalen Socket. Die
Sandbox blockiert diese Socket-Erzeugung mit `PermissionError`. Node-Workflow-,
Share-, DOM-Smoke- und Shared-Reimport-Tests bestanden. PyYAML ist vorhanden;
JSON5 fehlt. Es wurde nichts installiert.

## Sicherheitsgrenzen

Bis zur Freigabe werden keine realen Sammler gestartet. Ausgeschlossen sind
Secrets, Zugangsdaten, private Schlüssel, Prompts, Chat- und Memory-Inhalte,
Logs, Rohkonfigurationen, Umgebungsvariablen, IP-Adressen und personenbezogene
Daten. Es werden keine Dienste, Container oder Agent-Gateways verändert oder
neu gestartet.

Der vorgeschlagene erste Erhebungsumfang ist:

1. Linux: Betriebssystem, Kernel, logische CPU- und Arbeitsspeicher-Daten.
2. Optional Linux: Paketnamen und Versionen sowie systemweite systemd-
   Unit-Dateien mit Enablement-Status; kein Prozess- oder Kommandozeilen-
   Dump.
3. OpenClaw/Hermes/Codex/Claude-Code: nur ausdrücklich gewählte, lokale
   Metadatenpfade. Der vorhandene Sammler unterstützt in v0.5.0 konkret
   OpenClaw und Hermes; Codex und Claude Code sind noch nicht implementiert.
4. Docker/Podman: nur nach Benennung einer konkreten erlaubten Engine
   und Kontexts beziehungsweise ausdrücklich `podman --local`.
5. Kubernetes: nur nach Benennung eines erlaubten Contexts und optionaler
   Namensräume; keine automatische Context-Suche.

Ausgaben bleiben außerhalb des Git-Repositories; in den Bericht kommen nur
Summen und technische Lücken.

## Arbeitsplan

1. Freigabe des konkreten Sammler-Umfangs einholen.
2. Freigegebene Ergebnisdateien in einem privaten
   Verzeichnis erzeugen.
3. Abdeckung, Statusarten, Typen, Beziehungen und Lücken zusammengefasst
   prüfen; reale Inhalte nicht in den Projektbericht übernehmen.
4. KATASTER-Basis und neue Quellen über bewusste Source-Aliase zusammenführen.
5. Privaten HTML-Bericht erzeugen und Viewer nur auf `127.0.0.1:8765` testen.
6. Produktbewertung und gegebenenfalls kleine, synthetisch getestete
   Verbesserungen durchführen.

## Offene Freigabe

Vor der VM-Erhebung muss festgelegt werden, ob Paket-/systemd-Daten,
OpenClaw-/Hermes-Homes, ein Docker-/Podman-Kontext und ein Kubernetes-Context
beziehungsweise Namensraum geprüft werden dürfen.

