# Fogbound VR: instrukcja krok po kroku

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | [Français](fr.md) | [Deutsch](de.md) | [Italiano](it.md) | **Polski** | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

Stwórz wersję VR gry na PlayStation z 1999 roku na własne gogle Meta Quest, z własnej płyty.

**Gra nie jest dołączona.** To nieoficjalny projekt fanowski. Nie jest powiązany z firmą Konami ani przez nią wspierany. Projekt wciąż powstaje, ale w grę można już w pełni grać.

**Program i gra są po angielsku.** Dlatego przyciski programu podano tu po angielsku. Nazwy menu w telefonie, komputerze lub goglach mogą się trochę różnić.

## Czego potrzebujesz

- Komputera z systemem Windows 10 lub 11 (64-bitowym) albo Maca i około 3 GB wolnego miejsca.
- Gogli Meta Quest, telefonu z aplikacją **Meta Horizon** i kabla USB-C, który przesyła dane.
- Własnego, niezmienionego obrazu amerykańskiej płyty (SLUS-00707): jednego pliku `.bin` o rozmiarze dokładnie 616 494 480 bajtów. Wersje z innych regionów, na przykład europejska (PAL), nie działają.

Nie musisz instalować Pythona, Javy ani Android Studio.

## Włącz tryb programisty (tylko raz)

1. Zaloguj się na konto Meta, którego używasz w goglach, i [utwórz organizację programistów](https://developers.meta.com/vr/manage/organizations/create/). To nic nie kosztuje, a nazwa może być dowolna. Musisz mieć ukończone 18 lat.
2. [Zweryfikuj konto](https://developers.meta.com/vr/manage/verify/) numerem telefonu lub kartą płatniczą.
3. W aplikacji **Meta Horizon** w telefonie dotknij ikony gogli, potem swoich gogli, a potem **Headset Settings > Developer Mode** (ustawienia gogli > tryb programisty) i włącz ten tryb. Instrukcja firmy Meta jest [tutaj, po angielsku](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/).

## Podłącz gogle

4. Podłącz gogle Quest do komputera kablem USB-C i załóż je. Gdy pojawi się pytanie o debugowanie USB, wybierz **Zawsze zezwalaj z tego komputera** (Always allow from this computer).

## Pobierz program

5. Pobierz najnowszy plik zip z nazwą kończącą się na **Windows** lub **Mac** ze strony [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest) i rozpakuj cały folder.

## Stwórz i zainstaluj grę

6. Otwórz program:
   - **Windows:** otwórz **Fogbound Builder.exe**. Jeśli Windows ostrzeże o nieznanym wydawcy, wybierz **Więcej informacji > Uruchom mimo to**.
   - **Mac:** otwórz **Terminal**, wpisz `bash` i spację, przeciągnij **Fogbound Builder.command** do okna i naciśnij Return.
7. Wybierz swój plik `.bin` i folder na gotową aplikację.
8. Rozpocznij tworzenie:
   - **Windows:** zaznacz **Install on Quest via USB** (zainstaluj w goglach Quest przez USB), a potem naciśnij **Build and install** (stwórz i zainstaluj).
   - **Mac:** wybierz **Build and install** (stwórz i zainstaluj).
9. Nie zamykaj okna i nie odłączaj gogli, dopóki program nie poinformuje, że aplikacja jest zainstalowana. Może to potrwać ponad pół godziny.

## Graj

10. W goglach otwórz bibliotekę aplikacji, ustaw filtr na **Unknown Sources** (nieznane źródła) i otwórz **Fogbound XR Local**. Filtr w twoich goglach może wyglądać trochę inaczej.

## Pomoc

**Późniejsza aktualizacja:** użyj tego samego komputera i nie odinstalowuj starej wersji, bo to usuwa zapisane stany gry.

**Windows nie znajduje gogli?** Sprawdź kabel i zobacz w goglach, czy nie czeka tam pytanie o debugowanie USB. Jeśli to nie pomoże, wypróbuj [sterownik USB firmy Meta](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/): rozpakuj go, kliknij prawym przyciskiem plik `android_winusb.inf` i wybierz **Zainstaluj**. Komputer z Windows 11 używany do testów działa bez niego.

**Coś nie działa?** [Zgłoś problem tutaj](https://github.com/AveyCole/fogbound-vr/issues).

**Nie udostępniaj gotowej aplikacji (APK).** Zawiera kod i dane gry z twojej płyty.

## O projekcie

**Ten projekt powstaje z pomocą AI.** Kod napisano przy użyciu narzędzi AI (Claude i Codex) pod moim kierunkiem, a grę testuję ja. Nowe dźwięki to moje własne nagrania. To tłumaczenie też wykonano z pomocą AI: jeśli coś brzmi źle, [daj mi znać](https://github.com/AveyCole/fogbound-vr/issues).

**Szukam pomocy:** szukam osób, które pomogą zamienić pozostałe przerywniki filmowe w sceny VR z perspektywy pierwszej osoby, z postaciami, miejscami i głosami z samej gry. Jeśli znasz się na animacji, 3D, VR albo na tym, jak gra działa od środka, [przywitaj się tutaj](https://github.com/AveyCole/fogbound-vr/issues).

Przetestowano na goglach Quest 2. Wersja na Maca jest nowa i nikt jeszcze nie potwierdził pełnego tworzenia gry na Macu z prawdziwą płytą. Pozostałe informacje są [po angielsku](https://github.com/AveyCole/fogbound-vr).

## Wesprzyj projekt

Jak zawsze jest to darmowe, ale jeśli podoba ci się to, co robię, i chcesz postawić mi kawę albo wesprzeć dalszy rozwój, bardzo to docenię. Możesz to zrobić tutaj:

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
