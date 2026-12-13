[English](README.md) | [Deutsch](README.de.md)
# Sunket PV – Home-Assistant-Integration

Eine unabhängige Home-Assistant-Integration für Sunket-Hybridwechselrichter über das PV-Pro-Cloudportal.

* Getestet mit Home Assistant Core 2026.12.2

## Funktionen

- Aktuelle Wechselrichterdaten über die PV-Pro-Cloud-API
- PV-Erzeugung und Messwerte der einzelnen PV-Eingänge
- Batterieladezustand, Leistung, Spannung, Strom und Temperatur
- Energiezähler für das Laden und Entladen der Batterie
- Netzbezug und Netzeinspeisung
- Dreiphasige Messwerte des Stromnetzes
- Hausverbrauch und dreiphasige Messwerte
- Sensoren für den Energiefluss
- API-Verbindungsstatus und Diagnosewerte
- Einrichtung direkt über die Home-Assistant-Oberfläche
- Ausschließlich lesender API-Zugriff

## Unterstützte Hardware

Bisher getestet mit:

- Sunket EPH10000TL Hybridwechselrichter

Andere Sunket-Wechselrichtermodelle wurden bisher nicht verifiziert.

## Voraussetzungen

- Home Assistant 2026.3 oder neuer
- Ein Sunket-Wechselrichter mit Verbindung zum PV-Pro-Cloudportal
- Gültige Zugangsdaten für PV Pro
- Internetverbindung

## Installation

### Manuelle Installation

1. Dieses Repository herunterladen oder klonen.
2. Den Ordner `custom_components/sunket_pv` in das Verzeichnis `config/custom_components/` deiner Home-Assistant-Installation kopieren.
3. Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste** öffnen.
5. **Integration hinzufügen** auswählen.
6. Nach **Sunket PV** suchen.
7. PV-Pro-Benutzername, Passwort und Seriennummer des Wechselrichters eingeben.

## Konfiguration

Die Integration verwendet die Cloud-API des PV-Pro-Portals.

Das Standard-Aktualisierungsintervall beträgt 30 Sekunden.

Alle von dieser Integration verwendeten API-Operationen sind ausschließlich lesend. Einstellungen oder Betriebsparameter des Wechselrichters werden nicht verändert.

## Datenschutz und Sicherheit

- Die PV-Pro-Zugangsdaten werden im Config Entry von Home Assistant gespeichert.
- Zugangsdaten und Seriennummern dürfen niemals in öffentlichen Protokollen, Screenshots oder Repositories veröffentlicht werden.
- Die API-Kommunikation erfolgt über HTTPS.
- Diese Integration ist ein unabhängiges Community-Projekt und steht in keiner offiziellen Verbindung zu Sunket.

## Entwicklungsstand

Dieses Projekt befindet sich in aktiver Entwicklung.

Es wurde mit einem Sunket EPH10000TL und einem PV-Pro-Konto getestet. Andere Wechselrichtermodelle und Anlagenkonfigurationen müssen noch überprüft werden.

Rückmeldungen, Fehlerberichte und Beiträge zur Weiterentwicklung sind willkommen.

## Haftungsausschluss

Dies ist ein unabhängiges Community-Projekt. Die Nutzung erfolgt auf eigene Verantwortung. Die Entwickler übernehmen keine Haftung für Schäden oder Datenverluste, die durch die Verwendung entstehen.

## Lizenz

Weitere Informationen zur Lizenz stehen in der Datei LICENSE.