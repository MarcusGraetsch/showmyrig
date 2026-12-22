# ShowMyRig: Übersicht reduziert

Datum: 2026-12-22

## Lagebild

Die vorherige Oberfläche war zwar verständlicher, zeigte aber weiterhin zu viele technische Ebenen gleichzeitig. Der Nutzer musste sich durch Inventur, Beziehungen, Evidenz und Konfiguration arbeiten, bevor die wichtigsten Antworten sichtbar waren.

## Umgesetzte Änderungen

Die Startseite beantwortet jetzt fünf Fragen:

- Was ist hier installiert?
- Welche Agenten arbeiten hier?
- Welche Skills gibt es?
- Welche geplanten Jobs gibt es?
- Welche Software ist vorhanden?

Die Navigation enthält nur noch Overview, Agents & skills, Scheduled jobs, Installed software und Share. Architekturdetails und Evidenz bleiben in der Datenbasis erhalten, werden aber nicht mehr ungefragt gezeigt.

Das rechte Detailfenster zeigt nur noch Zweck, Status, Startzeit, Agent, Skills und wenige relevante Verbindungen. Interne IDs, Quellen, Versionsfelder, Belege und technische Attribute sind aus dieser Ansicht entfernt.

## Validierung

Der DOM-Smoke-Test und die Berichtserzeugung laufen erfolgreich. 29 von 30 Python-Tests laufen erfolgreich. Der verbleibende Serve-Test kann in dieser Sandbox keine lokale Socket-Verbindung öffnen.

Der private Bericht liegt außerhalb des Git-Repositories. Er läuft ausschließlich auf `127.0.0.1:18765`.

## Offen

Die Begriffe und Karten sollten jetzt im Browser auf einem kleinen und einem großen Bildschirm geprüft werden. Die technische Vollansicht braucht später einen eigenen Expertenmodus, der bewusst getrennt vom Überblick geöffnet wird.
