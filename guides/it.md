# Fogbound VR: guida passo passo

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | [Français](fr.md) | [Deutsch](de.md) | **Italiano** | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

Crea una versione in realtà virtuale del gioco PlayStation del 1999 per il tuo Meta Quest, a partire dal tuo disco.

**Il gioco non è incluso.** Questo è un progetto non ufficiale realizzato da fan. Non è affiliato a Konami né approvato da Konami. È ancora in sviluppo, ma è già completamente giocabile.

**Il programma e il gioco sono in inglese.** Per questo i pulsanti del programma sono riportati qui in inglese. I nomi dei menu sul telefono, sul computer o sul visore possono essere un po’ diversi.

## Che cosa ti serve

- Un PC con Windows 10 o 11 (64 bit) o un Mac, con circa 3 GB liberi.
- Un Meta Quest, un telefono con l’app **Meta Horizon** e un cavo USB-C che trasmetta dati.
- La tua immagine non modificata del disco americano (SLUS-00707): un file `.bin` di esattamente 616.494.480 byte. Le versioni di altre regioni, come quella europea (PAL), non funzionano.

Non devi installare Python, Java o Android Studio.

## Attiva la modalità sviluppatore (una sola volta)

1. Accedi con l’account Meta che usi sul visore e [crea un’organizzazione di sviluppatori](https://developers.meta.com/vr/manage/organizations/create/). È gratis e va bene qualsiasi nome. Devi avere almeno 18 anni.
2. [Verifica il tuo account](https://developers.meta.com/vr/manage/verify/) con un numero di telefono o una carta di pagamento.
3. Nell’app **Meta Horizon** sul telefono, tocca l’icona del visore, poi il tuo visore e poi **Impostazioni del visore > Modalità sviluppatore**, e attivala. Le istruzioni di Meta in italiano sono [qui](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=it_IT).

## Collega il visore

4. Collega il Quest al computer con il cavo USB-C e indossalo. Quando chiede di consentire il debug USB, scegli **Consenti sempre da questo computer**.

## Scarica il programma

5. Scarica lo zip più recente che finisce con **Windows** o **Mac** da [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest), poi estrai l’intera cartella.

## Crea e installa il gioco

6. Apri il programma:
   - **Windows:** apri **Fogbound Builder.exe**. Se Windows avvisa che l’autore è sconosciuto, scegli **Ulteriori informazioni > Esegui comunque**.
   - **Mac:** apri **Terminale**, scrivi `bash` e uno spazio, trascina **Fogbound Builder.command** nella finestra e premi Invio.
7. Scegli il tuo file `.bin` e una cartella per l’app finita.
8. Avvia la creazione:
   - **Windows:** spunta **Install on Quest via USB** (installa sul Quest tramite USB), poi premi **Build and install** (crea e installa).
   - **Mac:** scegli **Build and install** (crea e installa).
9. Lascia la finestra aperta e il visore collegato finché il programma non dice che è installato. Può volerci più di mezz’ora.

## Gioca

10. Sul visore, apri la libreria delle app, imposta il filtro su **Unknown Sources** (origini sconosciute) e apri **Fogbound XR Local**. Il filtro potrebbe essere un po’ diverso sul tuo visore.

## Aiuto

**Per aggiornare in seguito:** usa lo stesso computer e non disinstallare la vecchia versione, perché così si cancellano i salvataggi.

**Windows non trova il visore?** Controlla il cavo e guarda nel visore se appare la domanda sul debug USB. Se non basta, prova il [driver USB di Meta](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/): estrailo, fai clic destro su `android_winusb.inf` e scegli **Installa**. Il PC con Windows 11 usato per le prove funziona senza.

**Hai un problema?** [Segnalalo qui](https://github.com/AveyCole/fogbound-vr/issues).

**Non condividere l’app (APK) finita.** Contiene codice e dati del gioco presi dal tuo disco.

## Informazioni sul progetto

**Questo progetto è realizzato con l’aiuto dell’IA.** Il codice è stato scritto con strumenti di IA (Claude e Codex), sotto la mia direzione e con le mie prove di gioco. I nuovi suoni sono mie registrazioni. Anche questa traduzione è stata fatta con l’IA: se qualcosa suona male, [fammelo sapere](https://github.com/AveyCole/fogbound-vr/issues).

**Cerco aiuto:** cerco persone che aiutino a trasformare gli altri filmati in scene in realtà virtuale in prima persona, con i personaggi, i luoghi e le voci del gioco stesso. Se te ne intendi di animazione, 3D, realtà virtuale o di come funziona il gioco all’interno, [scrivi un saluto qui](https://github.com/AveyCole/fogbound-vr/issues).

Provato su un Quest 2. La versione per Mac è nuova e nessuno ha ancora confermato una creazione completa su un Mac con un disco reale. Le altre informazioni sono [in inglese](https://github.com/AveyCole/fogbound-vr).

## Sostieni il progetto

È gratis come sempre, ma se ami quello che ho fatto e vuoi offrirmi un caffè o sostenere lo sviluppo, lo apprezzerò immensamente. Puoi farlo a questi link:

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
