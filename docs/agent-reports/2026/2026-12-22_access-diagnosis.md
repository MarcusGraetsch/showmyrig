# ShowMyRig – Zugriffsdiagnose

## Lagebild

Die zuvor freigegebenen Docker-, Podman- und Kubernetes-Sammler konnten keine
Daten erfassen. Diese Diagnose war rein lesend. Es wurden keine Dienste
gestartet, gestoppt oder verändert.

## Befunde

- Docker-Client: installiert, Version 29.1.3.
- Docker-Server: nicht erreichbar. Der lokale Socket existiert, aber der
  Docker-Daemon läuft nicht.
- Podman-Client: installiert, Version 3.4.4. Eine lokale Engine antwortet
  nicht.
- Kubernetes-Client: installiert, Version 1.35.4.
- Beide vorhandenen Kubernetes-Contexts sind lokal eingetragen, aber ihre
  API-Server antworten nicht.
- Es laufen keine passenden Docker-, Podman-, kind- oder Kubernetes-Server-
  Prozesse.
- Die kubeconfig-Datei ist vorhanden und nur für root lesbar. Ihr Inhalt wurde
  nicht gelesen oder ausgegeben.

## Bewertung

Die fehlenden Docker- und Kubernetes-Daten sind ein Laufzeitbefund der VM und
kein nachgewiesener Fehler in den ShowMyRig-Sammlern. Ein Neustart oder eine
Aktivierung wäre eine Betriebsänderung und wurde deshalb nicht vorgenommen.

## Nächste Schritte

1. Falls diese Dienste benötigt werden, muss der Betreiber sie außerhalb
   dieses Validierungslaufs bewusst starten oder die korrekten laufenden
   Contexts bereitstellen.
2. Danach können die freigegebenen Sammler erneut ausgeführt werden.
3. Bis dahin bleibt der private Bericht auf Linux- und OpenClaw/Hermes-Daten
   begrenzt.

Soll ich nach dem bewussten Start der Dienste die Sammler erneut ausführen?

