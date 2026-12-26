# Fogbound VR: Schritt-für-Schritt-Anleitung

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | [Français](fr.md) | **Deutsch** | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

Erstelle eine VR-Version des PlayStation-Spiels von 1999 für deine eigene Meta Quest, aus deiner eigenen Disc.

**Das Spiel ist nicht enthalten.** Dies ist ein inoffizielles Fanprojekt. Es steht in keiner Verbindung zu Konami und wird nicht von Konami unterstützt. Es ist noch in Entwicklung, aber bereits vollständig spielbar.

**Das Programm und das Spiel sind auf Englisch.** Deshalb stehen die Schaltflächen des Programms hier auf Englisch. Die Menünamen auf deinem Handy, Computer oder Headset können etwas abweichen.

## Was du brauchst

- Einen PC mit Windows 10 oder 11 (64 Bit) oder einen Mac, mit etwa 3 GB freiem Speicherplatz.
- Eine Meta Quest, ein Handy mit der App **Meta Horizon** und ein USB-C-Kabel, das Daten überträgt.
- Dein eigenes unverändertes Abbild der US-Disc (SLUS-00707): eine `.bin`-Datei mit genau 616.494.480 Bytes. Versionen aus anderen Regionen, etwa die europäische (PAL), funktionieren nicht.

Du musst weder Python noch Java noch Android Studio installieren.

## Entwicklungsmodus einschalten (einmalig)

1. Melde dich mit dem Meta-Konto an, das du auf dem Headset benutzt, und [erstelle eine Entwicklerorganisation](https://developers.meta.com/vr/manage/organizations/create/). Das ist kostenlos und jeder Name ist möglich. Du musst mindestens 18 Jahre alt sein.
2. [Bestätige dein Konto](https://developers.meta.com/vr/manage/verify/) mit einer Telefonnummer oder einer Zahlungskarte.
3. Tippe in der App **Meta Horizon** auf deinem Handy auf das Headset-Symbol, dann auf dein Headset und dann auf **Headset-Einstellungen > Entwicklungsmodus**, und schalte ihn ein. Metas Anleitung auf Deutsch findest du [hier](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=de_DE).

## Headset anschließen

4. Schließe die Quest mit dem USB-C-Kabel an deinen Computer an und setze sie auf. Wenn sie fragt, ob USB-Debugging erlaubt werden soll, wähle **Von diesem Computer immer zulassen**.

## Programm herunterladen

5. Lade die neueste Zip-Datei, die auf **Windows** oder **Mac** endet, von [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest) herunter und entpacke den ganzen Ordner.

## Spiel erstellen und installieren

6. Öffne das Programm:
   - **Windows:** Öffne **Fogbound Builder.exe**. Wenn Windows vor einem unbekannten Herausgeber warnt, wähle **Weitere Informationen > Trotzdem ausführen**.
   - **Mac:** Öffne **Terminal**, tippe `bash` und ein Leerzeichen, ziehe **Fogbound Builder.command** in das Fenster und drücke die Eingabetaste (Return).
7. Wähle deine `.bin`-Datei und einen Ordner für die fertige App.
8. Starte die Erstellung:
   - **Windows:** Setze ein Häkchen bei **Install on Quest via USB** (per USB auf der Quest installieren) und klicke dann auf **Build and install** (erstellen und installieren).
   - **Mac:** Wähle **Build and install** (erstellen und installieren).
9. Lass das Fenster offen und das Headset angeschlossen, bis das Programm meldet, dass die App installiert ist. Das kann über eine halbe Stunde dauern.

## Spielen

10. Öffne auf dem Headset deine App-Bibliothek, stelle den Filter auf **Unknown Sources** (unbekannte Quellen) und öffne **Fogbound XR Local**. Der Filter kann auf deinem Headset etwas anders aussehen.

## Hilfe

**Später aktualisieren:** Benutze denselben Computer und deinstalliere die alte Version nicht, denn dabei werden deine Spielstände gelöscht.

**Windows findet das Headset nicht?** Prüfe das Kabel und schau im Headset nach, ob dort die Frage zum USB-Debugging steht. Wenn das nicht hilft, probiere [Metas USB-Treiber](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/): Entpacke ihn, klicke mit der rechten Maustaste auf `android_winusb.inf` und wähle **Installieren**. Der zum Testen benutzte PC mit Windows 11 funktioniert ohne ihn.

**Du kommst nicht weiter?** [Melde das Problem hier](https://github.com/AveyCole/fogbound-vr/issues).

**Gib die fertige App (APK) nicht weiter.** Sie enthält Spielcode und Daten von deiner Disc.

## Über dieses Projekt

**Dieses Projekt entsteht mit Hilfe von KI.** Der Code wurde mit KI-Werkzeugen (Claude und Codex) geschrieben, unter meiner Leitung und von mir im Spiel getestet. Die neuen Geräusche sind meine eigenen Aufnahmen. Auch diese Übersetzung wurde mit KI erstellt: Wenn etwas falsch klingt, [sag mir Bescheid](https://github.com/AveyCole/fogbound-vr/issues).

**Hilfe gesucht:** Ich suche Leute, die helfen, die übrigen Zwischensequenzen in VR-Szenen aus der Ich-Perspektive zu verwandeln, mit den Figuren, Orten und Stimmen des Spiels selbst. Wenn du dich mit Animation, 3D, VR oder dem Innenleben des Spiels auskennst, [sag hier Hallo](https://github.com/AveyCole/fogbound-vr/issues).

Getestet auf einer Quest 2. Die Mac-Version ist neu, und bisher hat noch niemand eine vollständige Erstellung auf einem Mac mit einer echten Disc bestätigt. Alle weiteren Informationen gibt es [auf Englisch](https://github.com/AveyCole/fogbound-vr).

## Unterstützen

Es ist wie immer kostenlos. Aber wenn dir gefällt, was ich gemacht habe, und du mir einen Kaffee ausgeben oder die weitere Entwicklung unterstützen möchtest, freue ich mich riesig. Das geht über diese Links:

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
