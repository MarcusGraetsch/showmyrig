# ShowMyRig: Skill-Herkunft und Abläufe

Datum: 2026-12-22

## Lagebild

Die reduzierte Startseite hatte die Beziehungen zwischen Zeitplan, Workflow, Agent und Skill zu stark verborgen. Gleichzeitig enthielt die Sammlung bei Skills bisher meist nur den Namen.

## Umgesetzte Änderungen

- Skills lesen jetzt nur sichere Kopfdaten aus der Datei.
- Eine Beschreibung wird als Kurztext angezeigt.
- Autor, Herkunft und eine vorhandene Quell-URL werden im privaten Bericht gespeichert.
- Offizielle Hermes-Skills erhalten die passende Hermes-Repository-URL, wenn der Autor eindeutig als Hermes oder Nous Research ausgewiesen ist.
- Lokale Skills ohne Kopfdaten erhalten eine kurze Zusammenfassung aus dem ersten beschreibenden Abschnitt. Beliebige Dateien ohne Überschrift werden nicht zusammengefasst.
- Private Prompt- und Nachrichteninhalte bleiben ausgeschlossen.
- Die Übersicht zeigt wieder sichtbare Ablaufketten: Zeitplan, Workflow, Agent und Skill/Werkzeug.
- Nicht erfasste Verbindungen werden sichtbar als „nicht erfasst“ markiert.

## Validierung

Die Collector-Tests, die Build-Tests und der DOM-Smoke-Test laufen erfolgreich. Die neue private HTML-Ansicht wurde erzeugt und der Loopback-Viewer auf Port 18765 neu gestartet.

## Offene Punkte

Für Community-Skills ohne URL im eigenen Kopfdaten kann ShowMyRig die Herkunft nicht sicher erraten. Dafür braucht es künftig einen geprüften Katalog oder eine manuelle Zuordnung. Der Ablauf wird ebenfalls nur so weit gezeichnet, wie echte Beziehungen gesammelt wurden.

Bitte prüfe im Browser zuerst den Abschnitt „How the work flows“ und danach „Skills catalog“.
